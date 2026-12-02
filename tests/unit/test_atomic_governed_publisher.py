"""Fictional atomic policy-gated publication: revocation and commit share one DB."""
import http.server
import json
import os
import shutil
import socket
import sqlite3
import ssl
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, contextmanager
from dataclasses import FrozenInstanceError, replace
from datetime import UTC, date, datetime, timedelta
from hashlib import sha256
from pathlib import Path
from threading import Barrier, Thread
from urllib.parse import parse_qs, urlsplit

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

import mirrormind.modules.evidence.remote_fence_head_client as remote_client
from mirrormind.modules.evidence.atomic_governed_publisher import (
    AtomicGovernedPublisher,
)
from mirrormind.modules.evidence.authority_transcript import (
    SignedAuthorityReceipt,
    _canonical_authority_receipt_message,
)
from mirrormind.modules.evidence.head_checkpoints import (
    SignedReviewHeadCheckpoint,
    _canonical_checkpoint_message,
)
from mirrormind.modules.evidence.intake_review import (
    SourceReviewDeclaration,
    prepare_source_review_packet,
)
from mirrormind.modules.evidence.integrated_fence_transcript import (
    SignedIntegratedFenceTransition,
    _canonical_fence_transition_message,
    classify_supplied_fence_fork,
    verify_integrated_fence_transcript,
)
from mirrormind.modules.evidence.integrated_head_fence import (
    SignedIntegratedHeadFence,
    _canonical_fence_message,
    _fence_sha256,
    verify_integrated_head_fence,
)
from mirrormind.modules.evidence.local_checkpoint_publisher import (
    GENESIS_PUBLICATION_HEAD,
    LocalCheckpointPublisher,
    SignedPublicationCommand,
    _canonical_publication_message,
    _decode,
    _packet_json,
    _receipt_digest,
    _serialize,
)
from mirrormind.modules.evidence.local_integrated_fence_registry import (
    LocalIntegratedFenceRegistry,
    _dump_link,
    _load_link,
)
from mirrormind.modules.evidence.operator_governance import (
    GENESIS_POLICY_HEAD,
    OperatorPolicyRevision,
    SignedOperatorPolicyEvent,
    _canonical_event_message,
)
from mirrormind.modules.evidence.remote_fence_head_service import (
    CurrentRemoteFenceHead,
    RemoteFenceHeadClockError,
    RemoteFenceHeadRequest,
    RemoteFenceHeadResponder,
    RemoteFenceHeadResponse,
    RemoteFenceHeadStoreError,
)
from mirrormind.modules.evidence.review_decisions import (
    GENESIS_HEAD,
    SignedReviewDecision,
    _canonical_review_message,
)
from mirrormind.modules.evidence.snapshots import stage_csv_snapshot
from mirrormind.modules.evidence.sqlite_review_registry import SQLiteReviewRegistry

NOW = date(2026, 11, 21)


def keypair():
    private = Ed25519PrivateKey.generate()
    public = private.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    return private, public


def synthetic_packet():
    raw = (
        b"series_id,observed_on,available_on,units\n"
        b"PRIVATE-SERIES,2011-01-05,2011-01-08,7\n"
    )
    staged = stage_csv_snapshot(raw, expected_sha256=sha256(raw).hexdigest())
    return prepare_source_review_packet(
        staged,
        SourceReviewDeclaration(
            source_kind="daily_csv", source_record_ref="SOURCE_REVIEW_001",
            snapshot_sha256=staged.sha256_hex,
            license_evidence_ref="LICENSE_NOTE_001",
            permission_evidence_ref="RIGHTS_REVIEW_001",
            privacy_review_ref="PRIVACY_REVIEW_001",
            intended_use="research_evaluation", retention_days=45,
            captured_on=date(2026, 11, 18),
        ),
        inspected_on=date(2026, 11, 19),
    )


def review_event(source, signer, sequence, previous, decision):
    event = SignedReviewDecision(
        review_ref=f"REVIEW_EVENT_{sequence:03d}",
        reviewer_key_id="REVIEW_KEY_001",
        sequence=sequence, previous_head_sha256=previous,
        packet_sha256=source.declaration_sha256,
        snapshot_sha256=source.snapshot_sha256,
        source_kind=source.source_kind,
        intended_use=source.intended_use,
        decision=decision,
        decided_on=date(2026, 11, 20) if sequence == 1 else NOW,
        expires_on=date(2026, 12, 20) if decision == "approve" else None,
        signature_hex="0" * 128,
    )
    return replace(
        event, signature_hex=signer.sign(_canonical_review_message(event)).hex()
    )


def policy_event(case, action, *, sequence=1, previous=GENESIS_POLICY_HEAD,
                 operator_id="OPERATOR_001", operator_public=None,
                 issued_on=date(2026, 11, 20)):
    event = SignedOperatorPolicyEvent(
        action=action, operator_key_id=operator_id,
        operator_public_key_hex=(
            case["operator_public"] if operator_public is None else operator_public
        ).hex(),
        sequence=sequence, previous_head_sha256=previous,
        issued_on=issued_on,
        expires_on=date(2026, 12, 20) if action == "enroll" else None,
        admin_key_ids=("POLICY_ADMIN_001", "POLICY_ADMIN_002"),
        first_signature_hex="0" * 128, second_signature_hex="0" * 128,
    )
    msg = _canonical_event_message(event)
    return replace(
        event, first_signature_hex=case["admin1"].sign(msg).hex(),
        second_signature_hex=case["admin2"].sign(msg).hex(),
    )


def signed_publication(case, *, review_revision, review_head,
                       sequence, previous_pub_head, policy=None):
    source = case["packet"]
    if policy is None:
        policy = case["gate"].snapshot(source, checked_on=NOW)
    checkpoint = SignedReviewHeadCheckpoint(
        anchor_key_id="CHECKPOINT_KEY_001",
        packet_sha256=source.declaration_sha256,
        snapshot_sha256=source.snapshot_sha256,
        source_kind=source.source_kind,
        intended_use=source.intended_use,
        review_revision=review_revision,
        review_head_sha256=review_head,
        anchor_sequence=sequence,
        issued_on=date(2026, 11, 20) if sequence == 1 else NOW,
        expires_on=date(2026, 11, 25),
        signature_hex="0" * 128,
    )
    checkpoint = replace(
        checkpoint,
        signature_hex=case["checkpoint_private"].sign(
            _canonical_checkpoint_message(checkpoint)
        ).hex(),
    )
    receipt = SignedAuthorityReceipt(
        checkpoint=checkpoint, witness_key_id="WITNESS_KEY_001",
        key_epoch=1, previous_receipt_sha256=previous_pub_head,
        witness_signature_hex="0" * 128,
    )
    receipt = replace(
        receipt, witness_signature_hex=case["witness_private"].sign(
            _canonical_authority_receipt_message(receipt)
        ).hex(),
    )
    command = SignedPublicationCommand(
        receipt=receipt, handoff=None,
        operator_key_id="OPERATOR_001",
        expected_sequence=sequence - 1,
        expected_receipt_sha256=previous_pub_head,
        operator_signature_hex="0" * 128,
        expected_policy_revision=policy.policy_revision,
        expected_policy_head_sha256=policy.policy_head_sha256,
    )
    return replace(
        command, operator_signature_hex=case["operator_private"].sign(
            _canonical_publication_message(command)
        ).hex(),
    )


def fixture(tmp_path):
    admin1, admin1_pub = keypair()
    admin2, admin2_pub = keypair()
    reviewer, reviewer_pub = keypair()
    checkpoint, checkpoint_pub = keypair()
    witness, witness_pub = keypair()
    operator, operator_pub = keypair()
    source = synthetic_packet()
    policy_admins = {
        "POLICY_ADMIN_001": admin1_pub,
        "POLICY_ADMIN_002": admin2_pub,
    }
    checkpoint_keys = {"CHECKPOINT_KEY_001": checkpoint_pub}
    witness_keys = {"WITNESS_KEY_001": witness_pub}
    path = tmp_path / "atomic-publications.db"
    gate = AtomicGovernedPublisher(
        path, administrator_public_keys=policy_admins,
        checkpoint_keys=checkpoint_keys, witness_keys=witness_keys,
        initial_witness_key_id="WITNESS_KEY_001", create=True,
    )
    review = SQLiteReviewRegistry(
        tmp_path / "review.db", {"REVIEW_KEY_001": reviewer_pub}, create=True,
    )
    first = review.append(
        source, review_event(source, reviewer, 1, GENESIS_HEAD, "approve"),
        expected_revision=0, expected_head_sha256=GENESIS_HEAD, checked_on=NOW,
    )
    return {
        "gate": gate, "path": path, "packet": source, "review": review,
        "reviewer": reviewer, "review_head": first.log_head_sha256,
        "admin1": admin1, "admin2": admin2,
        "admins": policy_admins, "checkpoint_keys": checkpoint_keys,
        "witness_keys": witness_keys, "checkpoint_private": checkpoint,
        "witness_private": witness, "operator_private": operator,
        "operator_public": operator_pub,
    }


def reopen(case, path=None, *, admins=None, checkpoint_keys=None):
    return AtomicGovernedPublisher(
        case["path"] if path is None else path,
        administrator_public_keys=case["admins"] if admins is None else admins,
        checkpoint_keys=(
            case["checkpoint_keys"] if checkpoint_keys is None else checkpoint_keys
        ),
        witness_keys=case["witness_keys"],
        initial_witness_key_id="WITNESS_KEY_001",
    )


def enroll(case):
    return case["gate"].append_policy(
        policy_event(case, "enroll"),
        expected_policy_revision=0,
        expected_policy_head_sha256=GENESIS_POLICY_HEAD,
        checked_on=NOW,
    )


def publish(case, command, *, policy, prior_pub_sequence=0,
            prior_pub_head=GENESIS_PUBLICATION_HEAD, gate=None, checked_on=NOW):
    return (case["gate"] if gate is None else gate).publish(
        case["packet"], command,
        expected_policy_revision=policy.revision,
        expected_policy_head_sha256=policy.head_sha256,
        expected_publication_sequence=prior_pub_sequence,
        expected_publication_head_sha256=prior_pub_head,
        checked_on=checked_on,
    )


def prepare_second(case, prior_head):
    old = case["review"].snapshot(case["packet"], checked_on=NOW)
    revoked = case["review"].append(
        case["packet"],
        review_event(
            case["packet"], case["reviewer"], 2,
            old.log_head_sha256, "revoke",
        ),
        expected_revision=1, expected_head_sha256=old.log_head_sha256,
        checked_on=NOW,
    )
    return signed_publication(
        case, review_revision=2, review_head=revoked.log_head_sha256,
        sequence=2, previous_pub_head=prior_head,
    )


def revoke(case, current):
    return case["gate"].append_policy(
        policy_event(
            case, "revoke", sequence=current.revision + 1,
            previous=current.head_sha256, issued_on=NOW,
        ),
        expected_policy_revision=current.revision,
        expected_policy_head_sha256=current.head_sha256,
        checked_on=NOW,
    )


def test_integrated_transaction_accepts_enrolled_key_and_reopens_without_authorizing(tmp_path):
    case = fixture(tmp_path)
    enrolled = enroll(case)
    command = signed_publication(
        case, review_revision=1, review_head=case["review_head"],
        sequence=1, previous_pub_head=GENESIS_PUBLICATION_HEAD,
    )
    published = publish(case, command, policy=enrolled)
    assert published.policy_revision == 1
    assert published.publication_sequence == 1
    assert published.review_revision == 1
    assert published.policy_head_sha256 == enrolled.head_sha256
    assert published.receipt()["publication_authorized"] is False
    assert published.receipt()["ingestion_authorized"] is False
    assert published.receipt()["forecast_eligible"] is False
    reopened = reopen(case)
    assert reopened.snapshot(case["packet"], checked_on=NOW) == published
    with pytest.raises(FrozenInstanceError):
        published.publication_sequence = 9
    for secret in ("OPERATOR_001", "PRIVATE-SERIES", "POLICY_ADMIN_001",
                   "SOURCE_REVIEW_001", "WITNESS_KEY_001"):
        assert secret not in str(published.receipt())


def test_revocation_before_publication_is_terminal_and_history_still_verifies(tmp_path):
    case = fixture(tmp_path)
    enrolled = enroll(case)
    first = publish(
        case, signed_publication(
            case, review_revision=1, review_head=case["review_head"],
            sequence=1, previous_pub_head=GENESIS_PUBLICATION_HEAD,
        ), policy=enrolled,
    )
    next_command = prepare_second(case, first.publication_head_sha256)
    revoked = revoke(case, enrolled)
    assert revoked.revision == 2
    with pytest.raises(ValueError, match="stale"):
        publish(
            case, next_command, policy=enrolled, prior_pub_sequence=1,
            prior_pub_head=first.publication_head_sha256,
        )
    with pytest.raises(ValueError, match="revoked"):
        publish(
            case, next_command, policy=revoked, prior_pub_sequence=1,
            prior_pub_head=first.publication_head_sha256,
        )
    state = reopen(case).snapshot(case["packet"], checked_on=NOW)
    assert state.publication_sequence == 1
    assert state.policy_revision == 2
    assert state.receipt()["publication_authorized"] is False


def test_publication_and_revocation_race_only_admits_if_publication_commits_first(tmp_path):
    case = fixture(tmp_path)
    enrolled = enroll(case)
    first = publish(
        case, signed_publication(
            case, review_revision=1, review_head=case["review_head"],
            sequence=1, previous_pub_head=GENESIS_PUBLICATION_HEAD,
        ), policy=enrolled,
    )
    second = prepare_second(case, first.publication_head_sha256)
    waiting = Barrier(2)
    writer_a = reopen(case)
    writer_b = reopen(case)

    def race_revoke():
        waiting.wait()
        return writer_a.append_policy(
            policy_event(case, "revoke", sequence=2,
                         previous=enrolled.head_sha256, issued_on=NOW),
            expected_policy_revision=1,
            expected_policy_head_sha256=enrolled.head_sha256,
            checked_on=NOW,
        )

    def race_publish():
        waiting.wait()
        try:
            return (
                "published",
                publish(case, second, gate=writer_b, policy=enrolled,
                        prior_pub_sequence=1,
                        prior_pub_head=first.publication_head_sha256),
            )
        except ValueError as error:
            if "stale" not in str(error):
                raise
            return "rejected", None

    with ThreadPoolExecutor(max_workers=2) as pool:
        future_a = pool.submit(race_revoke)
        future_b = pool.submit(race_publish)
        revoked = future_a.result()
        status, _ = future_b.result()
    after = reopen(case).snapshot(case["packet"], checked_on=NOW)
    assert revoked.revision == after.policy_revision == 2
    assert after.publication_sequence == (2 if status == "published" else 1)
    assert after.receipt()["publication_authorized"] is False
    with pytest.raises(ValueError, match="revoked"):
        publish(
            case, second, policy=revoked, prior_pub_sequence=after.publication_sequence,
            prior_pub_head=after.publication_head_sha256,
        )


def test_standalone_static_roster_publisher_cannot_open_guarded_schema(tmp_path):
    case = fixture(tmp_path)
    with pytest.raises(ValueError, match="integrated publisher requires"):
        LocalCheckpointPublisher(
            case["path"], checkpoint_keys=case["checkpoint_keys"],
            witness_keys=case["witness_keys"],
            operator_keys={"OPERATOR_001": case["operator_public"]},
            initial_witness_key_id="WITNESS_KEY_001",
        )


def test_unenrolled_expired_and_mismatched_operator_fail_closed(tmp_path):
    case = fixture(tmp_path)
    command = signed_publication(
        case, review_revision=1, review_head=case["review_head"],
        sequence=1, previous_pub_head=GENESIS_PUBLICATION_HEAD,
    )
    empty = case["gate"].snapshot(case["packet"], checked_on=NOW)
    with pytest.raises(ValueError, match="not enrolled"):
        publish(
            case, command,
            policy=OperatorPolicyRevision(
                revision=0, head_sha256=GENESIS_POLICY_HEAD,
                registered_count=0, checked_on=NOW,
            ),
        )
    enrolled = enroll(case)
    revoked = revoke(case, enrolled)
    with pytest.raises(ValueError, match="revoked"):
        publish(case, command, policy=revoked)
    assert empty.publication_sequence == 0


def test_role_conflicts_and_signed_admin_revocation_must_fail_without_mutation(tmp_path):
    case = fixture(tmp_path)
    initial = case["gate"].snapshot(case["packet"], checked_on=NOW)
    for forbidden in (
        case["admins"]["POLICY_ADMIN_001"],
        case["checkpoint_keys"]["CHECKPOINT_KEY_001"],
        case["witness_keys"]["WITNESS_KEY_001"],
    ):
        with pytest.raises(ValueError, match="conflicts|overlap"):
            case["gate"].append_policy(
                policy_event(case, "enroll", operator_public=forbidden),
                expected_policy_revision=0,
                expected_policy_head_sha256=GENESIS_POLICY_HEAD, checked_on=NOW,
            )
    assert case["gate"].snapshot(case["packet"], checked_on=NOW) == initial


def test_invalid_operator_signature_rejected_without_inserting_publication(tmp_path):
    case = fixture(tmp_path)
    enrolled = enroll(case)
    command = signed_publication(
        case, review_revision=1, review_head=case["review_head"],
        sequence=1, previous_pub_head=GENESIS_PUBLICATION_HEAD,
    )
    with pytest.raises(ValueError, match="signature invalid"):
        publish(
            case, replace(command, operator_signature_hex="a" * 128),
            policy=enrolled,
        )
    assert case["gate"].snapshot(
        case["packet"], checked_on=NOW,
    ).publication_sequence == 0


def test_failed_sql_publication_update_rolls_back_row_and_head(tmp_path):
    case = fixture(tmp_path)
    enrolled = enroll(case)
    command = signed_publication(
        case, review_revision=1, review_head=case["review_head"],
        sequence=1, previous_pub_head=GENESIS_PUBLICATION_HEAD,
    )
    with sqlite3.connect(case["path"]) as db:
        db.execute(
            "CREATE TRIGGER reject_publishing BEFORE UPDATE ON publication_heads "
            "BEGIN SELECT RAISE(ABORT, 'injected-gated-write-error'); END"
        )
    with pytest.raises(ValueError, match="without commit"):
        publish(case, command, policy=enrolled)
    with sqlite3.connect(case["path"]) as db:
        assert db.execute("SELECT COUNT(*) FROM publication_events").fetchone() == (0,)
        assert db.execute("SELECT COUNT(*) FROM publication_heads").fetchone() == (0,)
        db.execute("DROP TRIGGER reject_publishing")
    assert publish(case, command, policy=enrolled).publication_sequence == 1


def test_failed_sql_governance_update_rolls_back_policy_event(tmp_path):
    case = fixture(tmp_path)
    with sqlite3.connect(case["path"]) as db:
        db.execute(
            "CREATE TRIGGER reject_governance BEFORE UPDATE ON governance_head "
            "BEGIN SELECT RAISE(ABORT, 'injected-gated-policy-error'); END"
        )
    with pytest.raises(ValueError, match="without commit"):
        enroll(case)
    assert case["gate"].snapshot(case["packet"], checked_on=NOW).policy_revision == 0


def test_expired_operator_and_expired_checkpoint_are_rejected_at_write(tmp_path):
    case = fixture(tmp_path)
    enrolled = enroll(case)
    command = signed_publication(
        case, review_revision=1, review_head=case["review_head"],
        sequence=1, previous_pub_head=GENESIS_PUBLICATION_HEAD,
    )
    with pytest.raises(ValueError, match="expired"):
        publish(
            case, command, policy=enrolled, checked_on=date(2027, 1, 1),
        )


def test_corrupted_policy_or_publication_rows_fail_closed_on_read(tmp_path):
    case = fixture(tmp_path)
    enrolled = enroll(case)
    publish(
        case, signed_publication(
            case, review_revision=1, review_head=case["review_head"],
            sequence=1, previous_pub_head=GENESIS_PUBLICATION_HEAD,
        ), policy=enrolled,
    )
    with sqlite3.connect(case["path"]) as db:
        db.execute("DELETE FROM governance_events WHERE sequence=1")
    with pytest.raises(ValueError, match="gaps"):
        reopen(case).snapshot(case["packet"], checked_on=NOW)


def test_restored_valid_old_integrated_db_needs_independent_head_for_rollback(tmp_path):
    case = fixture(tmp_path)
    enrolled = enroll(case)
    first = publish(
        case, signed_publication(
            case, review_revision=1, review_head=case["review_head"],
            sequence=1, previous_pub_head=GENESIS_PUBLICATION_HEAD,
        ), policy=enrolled,
    )
    old_path = tmp_path / "older-gate.db"
    shutil.copyfile(case["path"], old_path)
    current = revoke(case, enrolled)
    old = reopen(case, old_path)
    assert old.snapshot(case["packet"], checked_on=NOW).policy_revision == 1
    assert old.snapshot(case["packet"], checked_on=NOW).publication_sequence == 1
    with pytest.raises(ValueError, match="external reference"):
        old.snapshot(
            case["packet"], checked_on=NOW,
            externally_expected_policy_head_sha256=current.head_sha256,
        )
    assert reopen(case).snapshot(case["packet"], checked_on=NOW).policy_revision == 2
    assert first.receipt()["ingestion_authorized"] is False


def test_reopen_rejects_changed_roster_and_create_overwrite(tmp_path):
    case = fixture(tmp_path)
    with pytest.raises(ValueError, match="refusing to overwrite"):
        AtomicGovernedPublisher(
            case["path"], administrator_public_keys=case["admins"],
            checkpoint_keys=case["checkpoint_keys"],
            witness_keys=case["witness_keys"],
            initial_witness_key_id="WITNESS_KEY_001", create=True,
        )
    _, unrelated = keypair()
    with pytest.raises(ValueError, match="roster mismatch"):
        reopen(case, checkpoint_keys={"CHECKPOINT_KEY_001": unrelated})


def test_two_publishers_same_head_only_one_winner(tmp_path):
    case = fixture(tmp_path)
    enrolled = enroll(case)
    command = signed_publication(
        case, review_revision=1, review_head=case["review_head"],
        sequence=1, previous_pub_head=GENESIS_PUBLICATION_HEAD,
    )
    first = reopen(case)
    second = reopen(case)

    def compete(gate):
        try:
            publish(case, command, policy=enrolled, gate=gate)
            return "won"
        except ValueError as error:
            if "stale" not in str(error):
                raise
            return "stale"

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(compete, (first, second)))
    assert sorted(results) == ["stale", "won"]
    assert reopen(case).snapshot(case["packet"], checked_on=NOW).publication_sequence == 1


def test_governed_signatures_are_domain_separated_from_legacy_and_fail_closed(tmp_path):
    case = fixture(tmp_path)
    enrolled = enroll(case)
    bound = signed_publication(
        case, review_revision=1, review_head=case["review_head"],
        sequence=1, previous_pub_head=GENESIS_PUBLICATION_HEAD,
    )
    assert bound.expected_policy_revision == 1
    assert bound.expected_policy_head_sha256 == enrolled.head_sha256
    legacy_proposal = replace(
        bound, expected_policy_revision=None, expected_policy_head_sha256=None,
        operator_signature_hex="0" * 128,
    )
    legacy = replace(
        legacy_proposal,
        operator_signature_hex=case["operator_private"].sign(
            _canonical_publication_message(legacy_proposal)
        ).hex(),
    )
    old_json = _serialize(legacy)
    assert "expected_policy_revision" not in old_json
    assert "expected_policy_head_sha256" not in old_json
    assert _decode(old_json) == legacy
    assert _canonical_publication_message(legacy) != _canonical_publication_message(bound)

    with pytest.raises(ValueError, match="bind current policy"):
        publish(case, legacy, policy=enrolled)
    with pytest.raises(ValueError, match="signature invalid"):
        publish(
            case, replace(bound, operator_signature_hex=legacy.operator_signature_hex),
            policy=enrolled,
        )
    with pytest.raises(ValueError, match="binding must be complete"):
        _serialize(replace(bound, expected_policy_head_sha256=None))
    with pytest.raises(ValueError, match="invalid publication policy binding"):
        _serialize(replace(bound, expected_policy_revision=True))
    assert case["gate"].snapshot(case["packet"], checked_on=NOW).publication_sequence == 0
    assert publish(case, bound, policy=enrolled).publication_sequence == 1


def test_unrevoked_operator_must_resign_after_independent_policy_change(tmp_path):
    case = fixture(tmp_path)
    enrolled = enroll(case)
    originally_signed = signed_publication(
        case, review_revision=1, review_head=case["review_head"],
        sequence=1, previous_pub_head=GENESIS_PUBLICATION_HEAD,
    )
    _, another_public = keypair()
    event = policy_event(
        case, "enroll", sequence=2, previous=enrolled.head_sha256,
        operator_id="OPERATOR_002", operator_public=another_public,
        issued_on=NOW,
    )
    advanced = case["gate"].append_policy(
        event, expected_policy_revision=1,
        expected_policy_head_sha256=enrolled.head_sha256, checked_on=NOW,
    )
    assert advanced.revision == 2
    with pytest.raises(ValueError, match="bind current policy"):
        publish(case, originally_signed, policy=advanced)
    assert case["gate"].snapshot(case["packet"], checked_on=NOW).publication_sequence == 0

    newly_signed = signed_publication(
        case, review_revision=1, review_head=case["review_head"],
        sequence=1, previous_pub_head=GENESIS_PUBLICATION_HEAD,
    )
    assert newly_signed.expected_policy_revision == 2
    result = publish(case, newly_signed, policy=advanced)
    assert reopen(case).snapshot(case["packet"], checked_on=NOW) == result


def test_existing_valid_v1_integrated_history_replays_before_new_v2_publication(tmp_path):
    case = fixture(tmp_path)
    enrolled = enroll(case)
    bound = signed_publication(
        case, review_revision=1, review_head=case["review_head"],
        sequence=1, previous_pub_head=GENESIS_PUBLICATION_HEAD,
    )
    old_proposal = replace(
        bound, expected_policy_revision=None, expected_policy_head_sha256=None,
        operator_signature_hex="0" * 128,
    )
    old_signed = replace(
        old_proposal, operator_signature_hex=case["operator_private"].sign(
            _canonical_publication_message(old_proposal)
        ).hex(),
    )
    # Simulate a pre-upgrade, correctly signed v1 event in an existing v1 DB.
    # The new public API must never admit such an unbound command again.
    old_head = _receipt_digest(old_signed.receipt)
    with sqlite3.connect(case["path"]) as db:
        db.execute(
            "INSERT INTO publication_heads VALUES(?,?,?,?)",
            (case["packet"].declaration_sha256, _packet_json(case["packet"]),
             1, old_head),
        )
        db.execute(
            "INSERT INTO publication_events VALUES(?,?,?)",
            (case["packet"].declaration_sha256, 1, _serialize(old_signed)),
        )
    historical = reopen(case).snapshot(case["packet"], checked_on=NOW)
    assert historical.publication_sequence == 1
    assert historical.publication_head_sha256 == old_head

    second = prepare_second(case, old_head)
    assert second.expected_policy_head_sha256 == enrolled.head_sha256
    current = publish(
        case, second, policy=enrolled, prior_pub_sequence=1,
        prior_pub_head=old_head,
    )
    assert current.publication_sequence == 2
    assert reopen(case).snapshot(case["packet"], checked_on=NOW) == current


def test_standalone_publisher_cannot_accept_policy_bound_v2_command(tmp_path):
    case = fixture(tmp_path)
    enroll(case)
    command = signed_publication(
        case, review_revision=1, review_head=case["review_head"],
        sequence=1, previous_pub_head=GENESIS_PUBLICATION_HEAD,
    )
    standalone = LocalCheckpointPublisher(
        tmp_path / "old-style-publisher.db",
        checkpoint_keys=case["checkpoint_keys"],
        witness_keys=case["witness_keys"],
        operator_keys={"OPERATOR_001": case["operator_public"]},
        initial_witness_key_id="WITNESS_KEY_001", create=True,
    )
    with pytest.raises(ValueError, match="requires atomic governed publisher"):
        standalone.publish(
            case["packet"], command, expected_sequence=0,
            expected_receipt_sha256=GENESIS_PUBLICATION_HEAD, checked_on=NOW,
        )
    assert standalone.snapshot(case["packet"], checked_on=NOW).sequence == 0


def test_policy_binding_tampering_in_stored_v2_history_invalidates_signature(tmp_path):
    case = fixture(tmp_path)
    enrolled = enroll(case)
    publish(
        case, signed_publication(
            case, review_revision=1, review_head=case["review_head"],
            sequence=1, previous_pub_head=GENESIS_PUBLICATION_HEAD,
        ), policy=enrolled,
    )
    with sqlite3.connect(case["path"]) as db:
        row = db.execute("SELECT command_json FROM publication_events").fetchone()
        encoded = json.loads(row[0])
        encoded["expected_policy_head_sha256"] = GENESIS_POLICY_HEAD
        db.execute(
            "UPDATE publication_events SET command_json=?",
            (json.dumps(encoded, separators=(",", ":"), sort_keys=True),),
        )
    with pytest.raises(ValueError, match="signature invalid"):
        reopen(case).snapshot(case["packet"], checked_on=NOW)


def signed_integrated_fence(case, signer, *, authority_sequence=1):
    state = case["gate"].snapshot(case["packet"], checked_on=NOW)
    draft = SignedIntegratedHeadFence(
        authority_key_id="INDEPENDENT_FENCE_001",
        authority_sequence=authority_sequence,
        packet_sha256=case["packet"].declaration_sha256,
        snapshot_sha256=case["packet"].snapshot_sha256,
        policy_revision=state.policy_revision,
        policy_head_sha256=state.policy_head_sha256,
        publication_sequence=state.publication_sequence,
        publication_head_sha256=state.publication_head_sha256,
        issued_on=NOW,
        expires_on=NOW + timedelta(days=7),
        signature_hex="0" * 128,
    )
    return replace(
        draft, signature_hex=signer.sign(_canonical_fence_message(draft)).hex()
    )


def check_integrated_fence(case, fence, public, *, gate=None, packet=None,
                           current_sequence=None, current_hash=None,
                           checked_on=NOW, trusted=None):
    return verify_integrated_head_fence(
        case["gate"] if gate is None else gate,
        case["packet"] if packet is None else packet,
        fence,
        trusted_fence_keys=(
            {"INDEPENDENT_FENCE_001": public} if trusted is None else trusted
        ),
        expected_current_authority_sequence=(
            fence.authority_sequence if current_sequence is None else current_sequence
        ),
        expected_current_fence_sha256=(
            _fence_sha256(fence) if current_hash is None else current_hash
        ),
        checked_on=checked_on,
    )


def test_signed_integrated_fence_matches_verified_heads_without_authorizing(tmp_path):
    case = fixture(tmp_path)
    enrolled = enroll(case)
    publish(
        case, signed_publication(
            case, review_revision=1, review_head=case["review_head"],
            sequence=1, previous_pub_head=GENESIS_PUBLICATION_HEAD,
        ), policy=enrolled,
    )
    signing_key, public = keypair()
    fence = signed_integrated_fence(case, signing_key)
    before = case["gate"].snapshot(case["packet"], checked_on=NOW)
    result = check_integrated_fence(case, fence, public)
    after = case["gate"].snapshot(case["packet"], checked_on=NOW)
    assert before == after
    assert result.policy_revision == 1
    assert result.publication_sequence == 1
    assert result.supplied_fence_sha256 == _fence_sha256(fence)
    assert result.receipt()["publication_authorized"] is False
    assert result.receipt()["ingestion_authorized"] is False
    assert result.receipt()["forecast_eligible"] is False
    for sensitive in ("OPERATOR_001", "PRIVATE-SERIES", "INDEPENDENT_FENCE_001"):
        assert sensitive not in str(result.receipt())
    assert reopen(case).snapshot(case["packet"], checked_on=NOW) == after


def test_signed_fence_detects_coherent_old_database_only_given_new_current_fence(tmp_path):
    case = fixture(tmp_path)
    enrolled = enroll(case)
    first = publish(
        case, signed_publication(
            case, review_revision=1, review_head=case["review_head"],
            sequence=1, previous_pub_head=GENESIS_PUBLICATION_HEAD,
        ), policy=enrolled,
    )
    signing_key, public = keypair()
    previous_fence = signed_integrated_fence(case, signing_key, authority_sequence=1)
    old_path = tmp_path / "signed-fence-old-coherent-backup.db"
    shutil.copyfile(case["path"], old_path)
    current = revoke(case, enrolled)
    assert current.revision == 2
    latest_fence = signed_integrated_fence(case, signing_key, authority_sequence=2)
    old = reopen(case, old_path)
    with pytest.raises(ValueError, match="heads differ"):
        check_integrated_fence(case, latest_fence, public, gate=old)
    # Counterexample: stale but self-consistent external pins do NOT give freshness.
    assert check_integrated_fence(
        case, previous_fence, public, gate=old,
    ).policy_revision == 1
    with pytest.raises(ValueError, match="expected external current"):
        check_integrated_fence(
            case, previous_fence, public, gate=old,
            current_sequence=latest_fence.authority_sequence,
            current_hash=_fence_sha256(latest_fence),
        )
    assert first.publication_sequence == 1
    assert check_integrated_fence(case, latest_fence, public).policy_revision == 2


def test_signed_fence_checks_publication_head_even_without_policy_change(tmp_path):
    case = fixture(tmp_path)
    enrolled = enroll(case)
    signing_key, public = keypair()
    empty_fence = signed_integrated_fence(case, signing_key, authority_sequence=1)
    publish(
        case, signed_publication(
            case, review_revision=1, review_head=case["review_head"],
            sequence=1, previous_pub_head=GENESIS_PUBLICATION_HEAD,
        ), policy=enrolled,
    )
    with pytest.raises(ValueError, match="heads differ"):
        check_integrated_fence(case, empty_fence, public)
    full_fence = signed_integrated_fence(case, signing_key, authority_sequence=2)
    assert check_integrated_fence(case, full_fence, public).publication_sequence == 1


def test_signed_fence_wrong_scope_signer_tampering_and_equivocation_fail(tmp_path):
    case = fixture(tmp_path)
    enroll(case)
    signer, public = keypair()
    _, outsider_public = keypair()
    fence = signed_integrated_fence(case, signer)
    with pytest.raises(ValueError, match="signature invalid"):
        check_integrated_fence(case, fence, outsider_public)
    with pytest.raises(ValueError, match="signer or source packet"):
        check_integrated_fence(
            case, fence, public,
            packet=replace(case["packet"], snapshot_sha256="a" * 64),
        )
    with pytest.raises(ValueError, match="expected external current"):
        check_integrated_fence(case, fence, public, current_hash="0" * 64)
    with pytest.raises(ValueError, match="expected external current"):
        check_integrated_fence(case, fence, public, current_sequence=2)
    altered = replace(fence, publication_head_sha256="a" * 64)
    with pytest.raises(ValueError, match="signature invalid"):
        check_integrated_fence(case, altered, public)
    different = replace(
        fence, expires_on=fence.expires_on - timedelta(days=1),
        signature_hex="0" * 128,
    )
    different = replace(
        different, signature_hex=signer.sign(_canonical_fence_message(different)).hex()
    )
    with pytest.raises(ValueError, match="expected external current"):
        check_integrated_fence(
            case, different, public, current_hash=_fence_sha256(fence)
        )
    assert _fence_sha256(different) != _fence_sha256(fence)


def test_signed_fence_bounds_expiry_bad_keys_and_type_confusion_fail(tmp_path):
    case = fixture(tmp_path)
    enroll(case)
    signer, public = keypair()
    fence = signed_integrated_fence(case, signer)
    with pytest.raises(ValueError, match="not yet valid"):
        check_integrated_fence(
            case, fence, public, checked_on=NOW - timedelta(days=1)
        )
    with pytest.raises(ValueError, match="expired"):
        check_integrated_fence(
            case, fence, public, checked_on=NOW + timedelta(days=8)
        )
    with pytest.raises(ValueError, match="invalid fields"):
        _canonical_fence_message(replace(fence, authority_sequence=True))
    with pytest.raises(ValueError, match="invalid fields"):
        _canonical_fence_message(
            replace(fence, expires_on=NOW + timedelta(days=31))
        )
    with pytest.raises(ValueError, match="malformed"):
        _fence_sha256(replace(fence, signature_hex="ff"))
    with pytest.raises(ValueError, match="invalid trusted"):
        check_integrated_fence(
            case, fence, public,
            trusted={"INDEPENDENT_FENCE_001": public, "DUPLICATE_FENCE_001": public},
        )
    with pytest.raises(ValueError, match="expected external current"):
        check_integrated_fence(case, fence, public, current_sequence=True)
    with pytest.raises(ValueError, match="signer or source packet"):
        check_integrated_fence(
            case, fence, public,
            trusted={"ANOTHER_FENCE_001": public},
        )


def dual_fence_keys():
    authority, authority_public = keypair()
    first_witness, first_public = keypair()
    second_witness, second_public = keypair()
    return (
        authority,
        {"INDEPENDENT_FENCE_001": authority_public},
        first_witness, second_witness,
        {"FENCE_WITNESS_001": first_public, "FENCE_WITNESS_002": second_public},
    )


def dual_fence_link(fence, prior_sequence, prior_digest, first, second,
                    *, witnessed_on=NOW):
    draft = SignedIntegratedFenceTransition(
        fence=fence,
        previous_authority_sequence=prior_sequence,
        previous_fence_sha256=prior_digest,
        witnessed_on=witnessed_on,
        witness_key_ids=("FENCE_WITNESS_001", "FENCE_WITNESS_002"),
        witness_signatures_hex=("0" * 128, "0" * 128),
    )
    message = _canonical_fence_transition_message(draft)
    return replace(
        draft, witness_signatures_hex=(
            first.sign(message).hex(), second.sign(message).hex()
        ),
    )


def check_dual_fence_transcript(case, links, authority_roster, witness_roster,
                                *, gate=None, anchor_sequence=0,
                                anchor_digest="0" * 64, current_sequence=None,
                                current_digest=None, checked_on=NOW):
    return verify_integrated_fence_transcript(
        case["gate"] if gate is None else gate,
        case["packet"], links,
        trusted_fence_keys=authority_roster,
        trusted_witness_keys=witness_roster,
        anchor_authority_sequence=anchor_sequence,
        anchor_fence_sha256=anchor_digest,
        expected_current_authority_sequence=(
            (links[-1].fence.authority_sequence if links else 0)
            if current_sequence is None else current_sequence
        ),
        expected_current_fence_sha256=(
            (_fence_sha256(links[-1].fence) if links else "0" * 64)
            if current_digest is None else current_digest
        ),
        checked_on=checked_on,
    )


def test_dual_witness_fence_chain_verified_against_integrated_local_snapshot(tmp_path):
    case = fixture(tmp_path)
    enrolled = enroll(case)
    auth, roster, witness1, witness2, witnesses = dual_fence_keys()
    first_fence = signed_integrated_fence(case, auth, authority_sequence=1)
    first_link = dual_fence_link(first_fence, 0, "0" * 64, witness1, witness2)
    revoke(case, enrolled)
    second_fence = signed_integrated_fence(case, auth, authority_sequence=2)
    second_link = dual_fence_link(
        second_fence, 1, _fence_sha256(first_fence), witness1, witness2,
    )
    before = case["gate"].snapshot(case["packet"], checked_on=NOW)
    result = check_dual_fence_transcript(
        case, (first_link, second_link), roster, witnesses,
    )
    assert case["gate"].snapshot(case["packet"], checked_on=NOW) == before
    assert result.validated_transitions == 2
    assert result.current_authority_sequence == 2
    assert result.current_fence_sha256 == _fence_sha256(second_fence)
    assert result.receipt()["publication_authorized"] is False
    assert result.receipt()["ingestion_authorized"] is False
    assert result.receipt()["forecast_eligible"] is False
    assert result.receipt()["freshness_status"] == "caller_pinned_not_independently_fetched"
    for token in ("OPERATOR_001", "PRIVATE-SERIES", "INDEPENDENT_FENCE_001"):
        assert token not in str(result.receipt())


def test_dual_fence_transcript_rejects_missing_hops_and_old_database_with_new_pin(
    tmp_path,
):
    case = fixture(tmp_path)
    enrolled = enroll(case)
    auth, roster, witness1, witness2, witnesses = dual_fence_keys()
    initial_fence = signed_integrated_fence(case, auth, authority_sequence=1)
    initial_link = dual_fence_link(
        initial_fence, 0, "0" * 64, witness1, witness2
    )
    old_database = tmp_path / "dual-fence-old-backup.db"
    shutil.copyfile(case["path"], old_database)
    revoke(case, enrolled)
    new_fence = signed_integrated_fence(case, auth, authority_sequence=2)
    successor = dual_fence_link(
        new_fence, 1, _fence_sha256(initial_fence), witness1, witness2
    )
    old = reopen(case, old_database)
    with pytest.raises(ValueError, match="SQLite heads differ"):
        check_dual_fence_transcript(
            case, (initial_link, successor), roster, witnesses, gate=old
        )
    # Old pins can still be replayed with the matching old local backup.
    old_result = check_dual_fence_transcript(
        case, (initial_link,), roster, witnesses, gate=old
    )
    assert old_result.current_authority_sequence == 1
    with pytest.raises(ValueError, match="terminal differs"):
        check_dual_fence_transcript(
            case, (initial_link,), roster, witnesses, gate=old,
            current_sequence=2, current_digest=_fence_sha256(new_fence),
        )
    for broken in (
        (successor,),
        (successor, initial_link),
        (initial_link, initial_link),
    ):
        with pytest.raises(ValueError, match="missing, forked or reversed"):
            check_dual_fence_transcript(case, broken, roster, witnesses)
    with pytest.raises(ValueError, match="missing, forked or reversed"):
        check_dual_fence_transcript(
            case, (initial_link, successor), roster, witnesses,
            anchor_digest="f" * 64,
        )
    assert check_dual_fence_transcript(
        case, (initial_link, successor), roster, witnesses,
    ).validated_transitions == 2


def test_dual_fence_transcript_rejects_forged_signatures_and_role_reuse(tmp_path):
    case = fixture(tmp_path)
    enroll(case)
    auth, roster, witness1, witness2, witnesses = dual_fence_keys()
    fence = signed_integrated_fence(case, auth, authority_sequence=1)
    link = dual_fence_link(fence, 0, "0" * 64, witness1, witness2)
    _, outsider_public = keypair()
    forged_authority_fence = replace(fence, policy_head_sha256="f" * 64)
    forged_authority_link = dual_fence_link(
        forged_authority_fence, 0, "0" * 64, witness1, witness2
    )
    with pytest.raises(ValueError, match="authority or dual-witness signature"):
        check_dual_fence_transcript(
            case, (forged_authority_link,), roster, witnesses
        )
    wrong_witness = replace(
        link, witness_signatures_hex=(
            link.witness_signatures_hex[0], "f" * 128
        ),
    )
    with pytest.raises(ValueError, match="authority or dual-witness signature"):
        check_dual_fence_transcript(case, (wrong_witness,), roster, witnesses)
    with pytest.raises(ValueError, match="authority or dual-witness signature"):
        check_dual_fence_transcript(
            case, (link,), roster,
            {"FENCE_WITNESS_001": witnesses["FENCE_WITNESS_001"],
             "FENCE_WITNESS_002": outsider_public},
        )
    with pytest.raises(ValueError, match="signing roles must be distinct"):
        check_dual_fence_transcript(
            case, (link,), roster,
            {"FENCE_WITNESS_001": roster["INDEPENDENT_FENCE_001"],
             "FENCE_WITNESS_002": witnesses["FENCE_WITNESS_002"]},
        )
    with pytest.raises(ValueError, match="key roster"):
        check_dual_fence_transcript(
            case, (link,), roster,
            {"FENCE_WITNESS_001": witnesses["FENCE_WITNESS_001"],
             "FENCE_WITNESS_002": witnesses["FENCE_WITNESS_001"]},
        )
    with pytest.raises(ValueError, match="malformed integrated fence transition"):
        _canonical_fence_transition_message(
            replace(link, witness_key_ids=(
                "FENCE_WITNESS_002", "FENCE_WITNESS_001"
            ))
        )


def test_two_valid_dual_witness_fence_successors_expose_unresolved_conflict(tmp_path):
    case = fixture(tmp_path)
    enroll(case)
    auth, roster, witness1, witness2, witnesses = dual_fence_keys()
    fence = signed_integrated_fence(case, auth, authority_sequence=1)
    first = dual_fence_link(fence, 0, "0" * 64, witness1, witness2)
    alternate_draft = replace(
        fence, expires_on=fence.expires_on - timedelta(days=1),
        signature_hex="0" * 128,
    )
    alternate_fence = replace(
        alternate_draft,
        signature_hex=auth.sign(_canonical_fence_message(alternate_draft)).hex(),
    )
    alternate = dual_fence_link(
        alternate_fence, 0, "0" * 64, witness1, witness2
    )
    conflict = classify_supplied_fence_fork(
        case["packet"], first, alternate,
        trusted_fence_keys=roster, trusted_witness_keys=witnesses,
        checked_on=NOW,
    )
    assert conflict.first_fence_sha256 != conflict.second_fence_sha256
    assert conflict.successor_authority_sequence == 1
    assert conflict.receipt()["status"] == (
        "observed_supplied_signed_fence_conflict_no_resolution"
    )
    assert conflict.receipt()["ingestion_authorized"] is False
    with pytest.raises(ValueError, match="no competing authenticated"):
        classify_supplied_fence_fork(
            case["packet"], first, first,
            trusted_fence_keys=roster, trusted_witness_keys=witnesses,
            checked_on=NOW,
        )
    forged = replace(
        alternate, witness_signatures_hex=("f" * 128, alternate.witness_signatures_hex[1])
    )
    with pytest.raises(ValueError, match="authority or dual-witness signature"):
        classify_supplied_fence_fork(
            case["packet"], first, forged,
            trusted_fence_keys=roster, trusted_witness_keys=witnesses,
            checked_on=NOW,
        )


def test_dual_fence_transcript_rejects_regressing_counters_and_unchanged_revision_fork(
    tmp_path,
):
    case = fixture(tmp_path)
    enrolled = enroll(case)
    auth, roster, witness1, witness2, witnesses = dual_fence_keys()
    first_fence = signed_integrated_fence(case, auth, authority_sequence=1)
    first_link = dual_fence_link(first_fence, 0, "0" * 64, witness1, witness2)
    revoke(case, enrolled)
    second_fence = signed_integrated_fence(case, auth, authority_sequence=2)
    bad_draft = replace(
        second_fence, policy_revision=0, signature_hex="0" * 128
    )
    bad_fence = replace(
        bad_draft, signature_hex=auth.sign(_canonical_fence_message(bad_draft)).hex()
    )
    regressed = dual_fence_link(
        bad_fence, 1, _fence_sha256(first_fence), witness1, witness2
    )
    with pytest.raises(ValueError, match="state counters regressed or forked"):
        check_dual_fence_transcript(
            case, (first_link, regressed), roster, witnesses,
        )
    fork_draft = replace(
        second_fence, policy_revision=1, signature_hex="0" * 128
    )
    same_revision_new_head = replace(
        fork_draft, signature_hex=auth.sign(_canonical_fence_message(fork_draft)).hex()
    )
    forged_head = dual_fence_link(
        same_revision_new_head, 1, _fence_sha256(first_fence),
        witness1, witness2,
    )
    with pytest.raises(ValueError, match="state counters regressed or forked"):
        check_dual_fence_transcript(
            case, (first_link, forged_head), roster, witnesses,
        )


def test_dual_fence_transcript_bounded_dates_types_and_local_expiry(tmp_path):
    case = fixture(tmp_path)
    enroll(case)
    auth, roster, witness1, witness2, witnesses = dual_fence_keys()
    fence = signed_integrated_fence(case, auth, authority_sequence=1)
    link = dual_fence_link(fence, 0, "0" * 64, witness1, witness2)
    with pytest.raises(ValueError, match="bounds or anchor"):
        check_dual_fence_transcript(case, (), roster, witnesses)
    with pytest.raises(ValueError, match="bounds or anchor"):
        check_dual_fence_transcript(
            case, (link,) * 33, roster, witnesses
        )
    with pytest.raises(ValueError, match="bounds or anchor"):
        check_dual_fence_transcript(
            case, (link,), roster, witnesses, anchor_sequence=True
        )
    with pytest.raises(ValueError, match="malformed integrated fence transition"):
        _canonical_fence_transition_message(
            replace(link, witnessed_on=NOW + timedelta(days=8))
        )
    with pytest.raises(ValueError, match="untrusted transition signer"):
        check_dual_fence_transcript(
            case, (link,), roster, witnesses, checked_on=NOW - timedelta(days=1),
        )
    with pytest.raises(ValueError, match="expired"):
        check_dual_fence_transcript(
            case, (link,), roster, witnesses, checked_on=NOW + timedelta(days=8),
        )
    future = dual_fence_link(
        fence, 0, "0" * 64, witness1, witness2,
        witnessed_on=NOW + timedelta(days=1),
    )
    with pytest.raises(ValueError, match="untrusted transition signer"):
        check_dual_fence_transcript(case, (future,), roster, witnesses)


def local_fence_registry(case, roster, witnesses, *, path=None, create=False,
                         gate=None, packet=None):
    return LocalIntegratedFenceRegistry(
        case["path"].parent / "separate-fence-registry.db" if path is None else path,
        case["gate"] if gate is None else gate,
        case["packet"] if packet is None else packet,
        trusted_fence_keys=roster,
        trusted_witness_keys=witnesses,
        create=create,
    )


def test_separate_signed_fence_registry_persists_verifiable_heads_after_reopen(tmp_path):
    case = fixture(tmp_path)
    enroll(case)
    authority, roster, first, second, witnesses = dual_fence_keys()
    registry = local_fence_registry(case, roster, witnesses, create=True)
    empty = registry.head(checked_on=NOW)
    assert empty.authority_sequence == 0
    assert empty.fence_sha256 == "0" * 64
    with pytest.raises(ValueError, match="no signed registry head"):
        registry.compare_local(checked_on=NOW)
    signed = signed_integrated_fence(case, authority, authority_sequence=1)
    link = dual_fence_link(signed, 0, "0" * 64, first, second)
    committed = registry.append(
        link, expected_authority_sequence=0,
        expected_fence_sha256="0" * 64, checked_on=NOW,
    )
    assert committed.authority_sequence == 1
    assert committed.fence_sha256 == _fence_sha256(signed)
    reopened = local_fence_registry(case, roster, witnesses)
    assert reopened.head(checked_on=NOW) == committed
    assert reopened.compare_local(checked_on=NOW) == committed
    assert reopened.head(checked_on=NOW).receipt()["publication_authorized"] is False
    assert reopened.head(checked_on=NOW).receipt()["ingestion_authorized"] is False
    assert reopened.head(checked_on=NOW).receipt()["forecast_eligible"] is False
    with sqlite3.connect(registry._path) as db:
        row = db.execute("SELECT signed_json FROM signed_transitions").fetchone()[0]
    assert "witness_signatures_hex" in row
    assert "authority_sequence" in row
    assert signed.signature_hex in row
    assert "PRIVATE-SERIES" not in row
    assert "OPERATOR_001" not in str(committed.receipt())


def test_separate_registry_detects_publisher_only_rollback_but_not_both(tmp_path):
    case = fixture(tmp_path)
    enrolled = enroll(case)
    authority, roster, first, second, witnesses = dual_fence_keys()
    registry = local_fence_registry(case, roster, witnesses, create=True)
    f1 = signed_integrated_fence(case, authority, authority_sequence=1)
    registry.append(
        dual_fence_link(f1, 0, "0" * 64, first, second),
        expected_authority_sequence=0,
        expected_fence_sha256="0" * 64, checked_on=NOW,
    )
    old_governed = tmp_path / "publisher-old-signed-state.db"
    old_registry = tmp_path / "registry-old-signed-state.db"
    shutil.copyfile(case["path"], old_governed)
    shutil.copyfile(registry._path, old_registry)
    revoked = revoke(case, enrolled)
    assert revoked.revision == 2
    f2 = signed_integrated_fence(case, authority, authority_sequence=2)
    registry.append(
        dual_fence_link(f2, 1, _fence_sha256(f1), first, second),
        expected_authority_sequence=1,
        expected_fence_sha256=_fence_sha256(f1), checked_on=NOW,
    )
    assert registry.compare_local(checked_on=NOW).authority_sequence == 2
    shutil.copyfile(old_governed, case["path"])
    assert registry.head(checked_on=NOW).authority_sequence == 2
    with pytest.raises(ValueError, match="SQLite heads differ"):
        registry.compare_local(checked_on=NOW)
    # The two files lack any external immutable latest pin; restore BOTH.
    shutil.copyfile(old_registry, registry._path)
    stale = local_fence_registry(case, roster, witnesses)
    assert stale.head(checked_on=NOW).authority_sequence == 1
    assert stale.compare_local(checked_on=NOW).authority_sequence == 1


def test_registry_atomic_cas_refuses_replay_stale_and_bad_predecessor(tmp_path):
    case = fixture(tmp_path)
    enroll(case)
    authority, roster, first, second, witnesses = dual_fence_keys()
    registry = local_fence_registry(case, roster, witnesses, create=True)
    f1 = signed_integrated_fence(case, authority, authority_sequence=1)
    link = dual_fence_link(f1, 0, "0" * 64, first, second)
    result = registry.append(
        link, expected_authority_sequence=0,
        expected_fence_sha256="0" * 64, checked_on=NOW,
    )
    with pytest.raises(ValueError, match="stale signed registry"):
        registry.append(
            link, expected_authority_sequence=0,
            expected_fence_sha256="0" * 64, checked_on=NOW,
        )
    f2 = signed_integrated_fence(case, authority, authority_sequence=2)
    mismatched = dual_fence_link(f2, 1, "f" * 64, first, second)
    with pytest.raises(ValueError, match="missing, forked or reversed"):
        registry.append(
            mismatched, expected_authority_sequence=1,
            expected_fence_sha256=result.fence_sha256, checked_on=NOW,
        )
    forged = replace(
        dual_fence_link(f2, 1, result.fence_sha256, first, second),
        witness_signatures_hex=("f" * 128, "f" * 128),
    )
    with pytest.raises(ValueError, match="authority or dual-witness signature"):
        registry.append(
            forged, expected_authority_sequence=1,
            expected_fence_sha256=result.fence_sha256, checked_on=NOW,
        )
    assert registry.head(checked_on=NOW) == result
    with sqlite3.connect(registry._path) as db:
        assert db.execute("SELECT COUNT(*) FROM signed_transitions").fetchone()[0] == 1


def test_registry_concurrent_same_head_only_one_signed_successor_commits(tmp_path):
    case = fixture(tmp_path)
    enroll(case)
    authority, roster, first, second, witnesses = dual_fence_keys()
    registry = local_fence_registry(case, roster, witnesses, create=True)
    f1 = signed_integrated_fence(case, authority, authority_sequence=1)
    branch = replace(
        f1, expires_on=f1.expires_on - timedelta(days=1),
        signature_hex="0" * 128,
    )
    f2 = replace(
        branch, signature_hex=authority.sign(_canonical_fence_message(branch)).hex()
    )
    candidates = (
        dual_fence_link(f1, 0, "0" * 64, first, second),
        dual_fence_link(f2, 0, "0" * 64, first, second),
    )
    barrier = Barrier(2)

    def race_append(link):
        independent = local_fence_registry(case, roster, witnesses)
        barrier.wait()
        try:
            return ("committed", independent.append(
                link, expected_authority_sequence=0,
                expected_fence_sha256="0" * 64, checked_on=NOW,
            ))
        except ValueError as exc:
            return ("refused", str(exc))

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(race_append, candidates))
    assert sorted(r[0] for r in results) == ["committed", "refused"]
    assert "stale signed registry" in next(
        val for outcome, val in results if outcome == "refused"
    )
    assert registry.head(checked_on=NOW).authority_sequence == 1
    assert registry.compare_local(checked_on=NOW).authority_sequence == 1
    with sqlite3.connect(registry._path) as db:
        assert db.execute("SELECT COUNT(*) FROM signed_transitions").fetchone()[0] == 1


def test_registry_commit_denial_rolls_back_insert_and_reopens(tmp_path, monkeypatch):
    case = fixture(tmp_path)
    enroll(case)
    authority, roster, first, second, witnesses = dual_fence_keys()
    registry = local_fence_registry(case, roster, witnesses, create=True)
    empty = registry.head(checked_on=NOW)
    signed = signed_integrated_fence(case, authority, authority_sequence=1)
    link = dual_fence_link(signed, 0, "0" * 64, first, second)
    original_connect = registry._connect
    denied: list[str] = []

    def connect_with_denied_commit():
        connection = original_connect()

        def authorize(action, first_arg, *_rest):
            if action == sqlite3.SQLITE_INSERT and first_arg == "signed_transitions":
                denied.append("insert-attempted")
            if action == sqlite3.SQLITE_TRANSACTION and first_arg == "COMMIT":
                denied.append("commit-denied")
                return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK

        connection.set_authorizer(authorize)
        return connection

    with monkeypatch.context() as patch:
        patch.setattr(registry, "_connect", connect_with_denied_commit)
        with pytest.raises(ValueError, match="signed registry append aborted without commit"):
            registry.append(
                link,
                expected_authority_sequence=0,
                expected_fence_sha256="0" * 64,
                checked_on=NOW,
            )

    assert denied == ["insert-attempted", "commit-denied"]
    reopened = local_fence_registry(case, roster, witnesses)
    assert reopened.head(checked_on=NOW) == empty
    with sqlite3.connect(registry._path) as db:
        assert db.execute("SELECT COUNT(*) FROM signed_transitions").fetchone()[0] == 0


def _registry_process_exit_probe(directory):
    """Child-only fixture: exit at the real append's pre-COMMIT boundary."""
    case = fixture(directory)
    enrolled = enroll(case)
    authority, roster, first, second, witnesses = dual_fence_keys()
    registry = local_fence_registry(case, roster, witnesses, create=True)
    f1 = signed_integrated_fence(case, authority, authority_sequence=1)
    link1 = dual_fence_link(f1, 0, "0" * 64, first, second)
    committed = registry.append(
        link1, expected_authority_sequence=0,
        expected_fence_sha256="0" * 64, checked_on=NOW,
    )
    assert registry.compare_local(checked_on=NOW) == committed
    assert revoke(case, enrolled).revision == 2
    f2 = signed_integrated_fence(case, authority, authority_sequence=2)
    link2 = dual_fence_link(f2, 1, committed.fence_sha256, first, second)
    # Export only public keys and fully signed fictional transitions, never private keys.
    public = {name: {k: v.hex() for k, v in keys.items()} for name, keys in (
        ("admins", case["admins"]), ("checkpoint_keys", case["checkpoint_keys"]),
        ("witness_keys", case["witness_keys"]), ("roster", roster),
        ("witnesses", witnesses),
    )}
    public.update({"first_link": _dump_link(link1), "second_link": _dump_link(link2),
                   "publisher_sha256": sha256(case["path"].read_bytes()).hexdigest()})
    with (directory / "public-probe.json").open("x", encoding="utf-8") as stream:
        json.dump(public, stream)

    class ExitBeforeCommit(sqlite3.Connection):
        def execute(self, sql, parameters=()):
            if sql == "COMMIT":
                assert self.in_transaction
                assert super().execute(
                    "SELECT seq,signed_json FROM signed_transitions ORDER BY seq"
                ).fetchall() == [(1, _dump_link(link1)), (2, _dump_link(link2))]
                print("verified successor inserted; COMMIT not executed", flush=True)
                # No Python finally, rollback, connection.close or normal interpreter exit.
                os._exit(73)
            return super().execute(sql, parameters)

    registry._connect = lambda: sqlite3.connect(
        registry._path, timeout=5, isolation_level=None, factory=ExitBeforeCommit,
    )
    registry.append(link2, expected_authority_sequence=1,
                    expected_fence_sha256=committed.fence_sha256, checked_on=NOW)
    raise AssertionError("append unexpectedly returned without interruption")


def test_registry_process_exit_before_commit_preserves_signed_predecessor(tmp_path):
    probe = tmp_path / "registry-crash-probe"
    probe.mkdir()
    test_module = Path(__file__).resolve()
    root = test_module.parents[2]
    result = subprocess.run(
        [sys.executable, "-c", ("import runpy, sys; from pathlib import Path; "
         "runpy.run_path(sys.argv[1])['_registry_process_exit_probe'](Path(sys.argv[2]))"),
         str(test_module), str(probe)],
        cwd=root, env={**os.environ, "PYTHONPATH": str(root / "src")},
        capture_output=True, text=True, timeout=30, check=False,
    )
    assert result.returncode == 73, result.stderr
    assert result.stdout.strip() == "verified successor inserted; COMMIT not executed"
    metadata = probe / "public-probe.json"
    assert metadata.stat().st_size < 32_768
    public = json.loads(metadata.read_text(encoding="utf-8"))
    assert set(public) == {"admins", "checkpoint_keys", "witness_keys", "roster",
                           "witnesses", "first_link", "second_link", "publisher_sha256"}
    keys = {name: {k: bytes.fromhex(v) for k, v in public[name].items()} for name in (
        "admins", "checkpoint_keys", "witness_keys", "roster", "witnesses",
    )}
    case = {"path": probe / "atomic-publications.db", "packet": synthetic_packet(),
            **keys}
    assert sha256(case["path"].read_bytes()).hexdigest() == public["publisher_sha256"]
    case["gate"] = reopen(case)
    registry = local_fence_registry(case, keys["roster"], keys["witnesses"])
    first, second = (_load_link(public[name]) for name in ("first_link", "second_link"))
    head = registry.head(checked_on=NOW)
    assert head.authority_sequence == 1
    assert head.fence_sha256 == _fence_sha256(first.fence)
    assert head.policy_revision == 1
    with closing(sqlite3.connect(registry._path)) as db:
        assert db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
        assert db.execute(
            "SELECT seq,signed_json FROM signed_transitions ORDER BY seq"
        ).fetchall() == [(1, public["first_link"])]
    assert case["gate"].snapshot(case["packet"], checked_on=NOW).policy_revision == 2
    with pytest.raises(ValueError, match="SQLite heads differ"):
        registry.compare_local(checked_on=NOW)
    recovered = registry.append(second, expected_authority_sequence=1,
                                expected_fence_sha256=head.fence_sha256, checked_on=NOW)
    reopened = local_fence_registry(case, keys["roster"], keys["witnesses"])
    assert reopened.compare_local(checked_on=NOW) == recovered
    assert recovered.authority_sequence == recovered.policy_revision == 2
    assert recovered.fence_sha256 == _fence_sha256(second.fence)
    for flag in ("publication_authorized", "ingestion_authorized", "forecast_eligible"):
        assert recovered.receipt()[flag] is False
    with closing(sqlite3.connect(reopened._path)) as db:
        assert db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
        assert db.execute(
            "SELECT seq,signed_json FROM signed_transitions ORDER BY seq"
        ).fetchall() == [(1, public["first_link"]), (2, public["second_link"])]
    with pytest.raises(ValueError, match="stale signed registry"):
        reopened.append(second, expected_authority_sequence=1,
                        expected_fence_sha256=head.fence_sha256, checked_on=NOW)
    assert reopened.head(checked_on=NOW) == recovered
    assert sha256(case["path"].read_bytes()).hexdigest() == public["publisher_sha256"]


def test_separate_registry_replay_catches_corruption_missing_link_and_bad_roster(tmp_path):
    case = fixture(tmp_path)
    enrolled = enroll(case)
    authority, roster, first, second, witnesses = dual_fence_keys()
    registry = local_fence_registry(case, roster, witnesses, create=True)
    f1 = signed_integrated_fence(case, authority, authority_sequence=1)
    registry.append(
        dual_fence_link(f1, 0, "0" * 64, first, second),
        expected_authority_sequence=0,
        expected_fence_sha256="0" * 64, checked_on=NOW,
    )
    revoke(case, enrolled)
    f2 = signed_integrated_fence(case, authority, authority_sequence=2)
    registry.append(
        dual_fence_link(f2, 1, _fence_sha256(f1), first, second),
        expected_authority_sequence=1,
        expected_fence_sha256=_fence_sha256(f1), checked_on=NOW,
    )
    with pytest.raises(ValueError, match="roster changed"):
        _, wrong_public = keypair()
        local_fence_registry(
            case, {"INDEPENDENT_FENCE_001": wrong_public}, witnesses,
        )
    with pytest.raises(ValueError, match="packet, schema or trusted roster changed"):
        with sqlite3.connect(registry._path) as db:
            db.execute("UPDATE registry_identity SET roster_sha=?", ("a" * 64,))
        registry.head(checked_on=NOW)
    with sqlite3.connect(registry._path) as db:
        db.execute("UPDATE registry_identity SET roster_sha=?", (registry._roster_digest,))
        db.execute("DELETE FROM signed_transitions WHERE seq=1")
    with pytest.raises(ValueError, match="missing or diverging"):
        registry.head(checked_on=NOW)
    with sqlite3.connect(registry._path) as db:
        db.execute("UPDATE signed_transitions SET seq=1 WHERE seq=2")
        db.execute("UPDATE signed_transitions SET signed_json='{}' WHERE seq=1")
    with pytest.raises(ValueError, match="malformed stored signed registry"):
        registry.head(checked_on=NOW)


def test_separate_registry_rejects_missing_recreate_alias_and_expiry(tmp_path):
    case = fixture(tmp_path)
    enroll(case)
    authority, roster, first, second, witnesses = dual_fence_keys()
    missing = tmp_path / "missing-fence-registry.db"
    with pytest.raises(ValueError, match="file absent"):
        local_fence_registry(case, roster, witnesses, path=missing)
    with pytest.raises(ValueError, match="separate safe"):
        local_fence_registry(
            case, roster, witnesses, path=case["path"], create=True
        )
    registry = local_fence_registry(case, roster, witnesses, create=True)
    with pytest.raises(ValueError, match="recreate existing"):
        local_fence_registry(case, roster, witnesses, create=True)
    f1 = signed_integrated_fence(case, authority, authority_sequence=1)
    registry.append(
        dual_fence_link(f1, 0, "0" * 64, first, second),
        expected_authority_sequence=0,
        expected_fence_sha256="0" * 64, checked_on=NOW,
    )
    with pytest.raises(ValueError, match="expired"):
        registry.compare_local(checked_on=NOW + timedelta(days=8))
    registry._path.unlink()
    with pytest.raises(ValueError, match="file unavailable"):
        registry.head(checked_on=NOW)
    with pytest.raises(ValueError, match="file unavailable"):
        registry.compare_local(checked_on=NOW)


def test_separate_registry_rejects_missed_publisher_update_until_refenced(tmp_path):
    case = fixture(tmp_path)
    enrolled = enroll(case)
    authority, roster, first, second, witnesses = dual_fence_keys()
    registry = local_fence_registry(case, roster, witnesses, create=True)
    f1 = signed_integrated_fence(case, authority, authority_sequence=1)
    registry.append(
        dual_fence_link(f1, 0, "0" * 64, first, second),
        expected_authority_sequence=0,
        expected_fence_sha256="0" * 64, checked_on=NOW,
    )
    revoke(case, enrolled)
    assert registry.head(checked_on=NOW).authority_sequence == 1
    with pytest.raises(ValueError, match="SQLite heads differ"):
        registry.compare_local(checked_on=NOW)
    f2 = signed_integrated_fence(case, authority, authority_sequence=2)
    registry.append(
        dual_fence_link(f2, 1, _fence_sha256(f1), first, second),
        expected_authority_sequence=1,
        expected_fence_sha256=_fence_sha256(f1), checked_on=NOW,
    )
    assert registry.compare_local(checked_on=NOW).authority_sequence == 2


REMOTE_FENCE_ENDPOINT = "https://head-authority.example.org/v1/integrated-fence/head"
REMOTE_FENCE_SERVICE = "REMOTE_AUTHORITY_001"
REMOTE_FENCE_KEY_ID = "REMOTE_HEAD_KEY_001"
REMOTE_NONCE = "b" * 64
REMOTE_TIME = datetime(2026, 11, 21, 12, 0, tzinfo=UTC)


def prepared_remote_registry(tmp_path):
    case = fixture(tmp_path)
    enrolled = enroll(case)
    authority, roster, witness1, witness2, witnesses = dual_fence_keys()
    registry = local_fence_registry(case, roster, witnesses, create=True)
    first_fence = signed_integrated_fence(case, authority, authority_sequence=1)
    registry.append(
        dual_fence_link(first_fence, 0, "0" * 64, witness1, witness2),
        expected_authority_sequence=0,
        expected_fence_sha256="0" * 64,
        checked_on=NOW,
    )
    service, service_public = keypair()
    return {
        "case": case,
        "enrolled": enrolled,
        "registry": registry,
        "authority": authority,
        "witness1": witness1,
        "witness2": witness2,
        "service": service,
        "service_roster": {REMOTE_FENCE_KEY_ID: service_public},
        "first_fence": first_fence,
    }


def make_signed_remote_head(bundle, *, nonce=REMOTE_NONCE,
                            at=REMOTE_TIME, authority_sequence=None,
                            fence_sha256=None, endpoint=REMOTE_FENCE_ENDPOINT,
                            service_id=REMOTE_FENCE_SERVICE):
    current = bundle["registry"].head(checked_on=NOW)
    packet = bundle["case"]["packet"]
    draft = remote_client.SignedRemoteFenceHead(
        service_id=service_id,
        service_key_id=REMOTE_FENCE_KEY_ID,
        endpoint=endpoint,
        nonce_hex=nonce,
        packet_sha256=packet.declaration_sha256,
        snapshot_sha256=packet.snapshot_sha256,
        authority_sequence=(
            current.authority_sequence
            if authority_sequence is None else authority_sequence
        ),
        fence_sha256=(
            current.fence_sha256 if fence_sha256 is None else fence_sha256
        ),
        issued_at_utc=at.strftime("%Y-%m-%dT%H:%M:%SZ"),
        expires_at_utc=(at + timedelta(seconds=70)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        signature_hex="0" * 128,
    )
    return replace(
        draft, signature_hex=bundle["service"].sign(
            remote_client._canonical_remote_message(draft)
        ).hex(),
    )


def check_remote_head(bundle, signed, *, nonce=REMOTE_NONCE,
                      endpoint=REMOTE_FENCE_ENDPOINT,
                      service_id=REMOTE_FENCE_SERVICE,
                      trusted=None, checked_at=REMOTE_TIME):
    return remote_client.verify_challenged_remote_head(
        bundle["registry"], remote_client._signed_wire(signed),
        requested_nonce_hex=nonce,
        service_id=service_id,
        endpoint=endpoint,
        trusted_service_keys=(
            bundle["service_roster"] if trusted is None else trusted
        ),
        checked_at=checked_at,
    )


class _InMemoryRemoteHeadStore:
    def __init__(self, record=None, *, failure=None):
        self.record = record
        self.failure = failure
        self.requested_packets = []

    def read_current(self, packet_sha256):
        self.requested_packets.append(packet_sha256)
        if self.failure is not None:
            raise self.failure
        return self.record


def remote_head_record(bundle, **overrides):
    current = bundle["registry"].compare_local(checked_on=NOW)
    packet = bundle["case"]["packet"]
    values = {
        "packet_sha256": packet.declaration_sha256,
        "snapshot_sha256": packet.snapshot_sha256,
        "authority_sequence": current.authority_sequence,
        "fence_sha256": current.fence_sha256,
    }
    values.update(overrides)
    return CurrentRemoteFenceHead(**values)


def remote_head_request(bundle, *, nonce=REMOTE_NONCE, packet_sha256=None, **overrides):
    packet = bundle["case"]["packet"]
    request = {
        "method": "GET",
        "path": "/v1/integrated-fence/head",
        "query_string": (
            f"nonce={nonce}&packet_sha256="
            f"{packet.declaration_sha256 if packet_sha256 is None else packet_sha256}"
        ),
        "accept": "application/json",
    }
    request.update(overrides)
    return RemoteFenceHeadRequest(**request)


def remote_head_responder(bundle, store, **overrides):
    non_service_keys = {
        **bundle["registry"]._fence_keys,
        **bundle["registry"]._witness_keys,
    }
    config = {
        "service_id": REMOTE_FENCE_SERVICE,
        "service_key_id": REMOTE_FENCE_KEY_ID,
        "endpoint": REMOTE_FENCE_ENDPOINT,
        "signing_key": bundle["service"],
        "non_service_public_keys": non_service_keys,
        "store": store,
        "clock": lambda: REMOTE_TIME,
        "ttl_seconds": 70,
    }
    config.update(overrides)
    return RemoteFenceHeadResponder(**config)


@contextmanager
def _loopback_https_remote_head_server(tmp_path, monkeypatch, responder):
    """Adapt the typed responder through real local TLS and HTTP framing only."""
    hostname = urlsplit(REMOTE_FENCE_ENDPOINT).hostname
    assert hostname == "head-authority.example.org"
    now = datetime.now(UTC).replace(tzinfo=None)
    ca_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    ca_name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "MirrorMind test CA")])
    ca_certificate = (
        x509.CertificateBuilder()
        .subject_name(ca_name)
        .issuer_name(ca_name)
        .public_key(ca_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(days=1))
        .not_valid_after(now + timedelta(days=30))
        .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
        .add_extension(
            x509.KeyUsage(
                digital_signature=True,
                content_commitment=False,
                key_encipherment=False,
                data_encipherment=False,
                key_agreement=False,
                key_cert_sign=True,
                crl_sign=True,
                encipher_only=False,
                decipher_only=False,
            ),
            critical=True,
        )
        .add_extension(
            x509.SubjectKeyIdentifier.from_public_key(ca_key.public_key()),
            critical=False,
        )
        .sign(ca_key, hashes.SHA256())
    )
    server_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    server_name = x509.Name([
        x509.NameAttribute(NameOID.COMMON_NAME, hostname),
    ])
    server_certificate = (
        x509.CertificateBuilder()
        .subject_name(server_name)
        .issuer_name(ca_certificate.subject)
        .public_key(server_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(days=1))
        .not_valid_after(now + timedelta(days=7))
        .add_extension(
            x509.SubjectAlternativeName([x509.DNSName(hostname)]),
            critical=False,
        )
        .add_extension(
            x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]),
            critical=False,
        )
        .add_extension(
            x509.KeyUsage(
                digital_signature=True,
                content_commitment=False,
                key_encipherment=True,
                data_encipherment=False,
                key_agreement=False,
                key_cert_sign=False,
                crl_sign=False,
                encipher_only=False,
                decipher_only=False,
            ),
            critical=True,
        )
        .add_extension(
            x509.AuthorityKeyIdentifier.from_issuer_public_key(ca_key.public_key()),
            critical=False,
        )
        .add_extension(
            x509.SubjectKeyIdentifier.from_public_key(server_key.public_key()),
            critical=False,
        )
        .sign(ca_key, hashes.SHA256())
    )
    ca_path = tmp_path / "remote-head-test-ca.pem"
    certificate_path = tmp_path / "remote-head-test-server.pem"
    key_path = tmp_path / "remote-head-test-server-key.pem"
    ca_path.write_bytes(ca_certificate.public_bytes(Encoding.PEM))
    certificate_path.write_bytes(server_certificate.public_bytes(Encoding.PEM))
    key_path.write_bytes(server_key.private_bytes(
        Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ))

    seen_paths = []

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            seen_paths.append(self.path)
            parts = urlsplit(self.path)
            request = RemoteFenceHeadRequest(
                method=self.command,
                path=parts.path,
                query_string=parts.query,
                accept=self.headers.get("Accept", ""),
            )
            response = responder.respond(request)
            self.send_response(response.status_code)
            for name, value in response.headers.items():
                self.send_header(name, value)
            self.end_headers()
            if response.body:
                self.wfile.write(response.body)
            self.close_connection = True

        def log_message(self, _format, *_args):
            return

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.daemon_threads = True
    server_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    server_context.minimum_version = ssl.TLSVersion.TLSv1_2
    server_context.load_cert_chain(certificate_path, key_path)
    server.socket = server_context.wrap_socket(server.socket, server_side=True)
    port = server.server_address[1]
    original_getaddrinfo = socket.getaddrinfo
    original_create_default_context = ssl.create_default_context

    def resolve_test_service(host, service_port, family=0, type=0, proto=0, flags=0):
        if host == hostname and service_port == 443:
            return original_getaddrinfo(
                "127.0.0.1", port, family, type, proto, flags,
            )
        return original_getaddrinfo(
            host, service_port, family, type, proto, flags,
        )

    def trust_test_ca(*args, **kwargs):
        kwargs["cafile"] = str(ca_path)
        return original_create_default_context(*args, **kwargs)

    monkeypatch.setattr(socket, "getaddrinfo", resolve_test_service)
    monkeypatch.setattr(ssl, "create_default_context", trust_test_ca)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield seen_paths
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
        assert not thread.is_alive()


def test_remote_head_service_response_round_trips_through_existing_client(tmp_path):
    bundle = prepared_remote_registry(tmp_path)
    store = _InMemoryRemoteHeadStore(remote_head_record(bundle))
    responder = remote_head_responder(bundle, store)

    response = responder.respond(remote_head_request(bundle))

    assert type(response) is RemoteFenceHeadResponse
    assert response.status_code == 200
    assert response.headers["Content-Type"] == "application/json"
    assert response.headers["Cache-Control"] == "no-store"
    assert 0 < len(response.body) <= 4096
    assert store.requested_packets == [bundle["case"]["packet"].declaration_sha256]
    result = remote_client.verify_challenged_remote_head(
        bundle["registry"], response.body,
        requested_nonce_hex=REMOTE_NONCE,
        service_id=REMOTE_FENCE_SERVICE,
        endpoint=REMOTE_FENCE_ENDPOINT,
        trusted_service_keys=bundle["service_roster"],
        checked_at=REMOTE_TIME,
    )
    assert result.authority_sequence == 1
    assert result.receipt()["publication_authorized"] is False
    assert result.receipt()["ingestion_authorized"] is False
    assert result.receipt()["forecast_eligible"] is False


def test_remote_head_client_completes_loopback_https_round_trip_without_grants(
    tmp_path, monkeypatch,
):
    bundle = prepared_remote_registry(tmp_path)
    store = _InMemoryRemoteHeadStore(remote_head_record(bundle))
    responder = remote_head_responder(bundle, store)
    before = bundle["registry"].compare_local(checked_on=NOW)
    monkeypatch.setattr(remote_client, "_local_utc_now", lambda: REMOTE_TIME)

    with _loopback_https_remote_head_server(tmp_path, monkeypatch, responder) as paths:
        result = remote_client.fetch_and_compare_remote_head(
            bundle["registry"],
            endpoint=REMOTE_FENCE_ENDPOINT,
            service_id=REMOTE_FENCE_SERVICE,
            trusted_service_keys=bundle["service_roster"],
        )

    after = bundle["registry"].compare_local(checked_on=NOW)
    query = parse_qs(urlsplit(paths[0]).query, strict_parsing=True)
    receipt = result.receipt()
    assert result.authority_sequence == before.authority_sequence == after.authority_sequence
    assert result.current_fence_sha256 == before.fence_sha256 == after.fence_sha256
    assert query["packet_sha256"] == [bundle["case"]["packet"].declaration_sha256]
    assert len(query["nonce"][0]) == 64
    assert store.requested_packets == [bundle["case"]["packet"].declaration_sha256]
    assert receipt["publication_authorized"] is False
    assert receipt["ingestion_authorized"] is False
    assert receipt["forecast_eligible"] is False


def test_remote_head_client_rejects_loopback_https_mismatch_expiry_and_outages(
    tmp_path, monkeypatch,
):
    bundle = prepared_remote_registry(tmp_path)
    valid_record = remote_head_record(bundle)
    store = _InMemoryRemoteHeadStore(valid_record)
    responder = remote_head_responder(bundle, store)
    before = bundle["registry"].compare_local(checked_on=NOW)
    monkeypatch.setattr(remote_client, "_local_utc_now", lambda: REMOTE_TIME)

    with _loopback_https_remote_head_server(tmp_path, monkeypatch, responder) as paths:
        store.record = remote_head_record(
            bundle,
            authority_sequence=valid_record.authority_sequence + 1,
            fence_sha256="f" * 64,
        )
        with pytest.raises(ValueError, match="differs from local signed registry"):
            remote_client.fetch_and_compare_remote_head(
                bundle["registry"], endpoint=REMOTE_FENCE_ENDPOINT,
                service_id=REMOTE_FENCE_SERVICE,
                trusted_service_keys=bundle["service_roster"],
            )

        store.record = valid_record
        monkeypatch.setattr(
            remote_client,
            "_local_utc_now",
            lambda: REMOTE_TIME + timedelta(seconds=70),
        )
        with pytest.raises(ValueError, match="expired at checked UTC"):
            remote_client.fetch_and_compare_remote_head(
                bundle["registry"], endpoint=REMOTE_FENCE_ENDPOINT,
                service_id=REMOTE_FENCE_SERVICE,
                trusted_service_keys=bundle["service_roster"],
            )

        monkeypatch.setattr(remote_client, "_local_utc_now", lambda: REMOTE_TIME)
        store.failure = RemoteFenceHeadStoreError("private synthetic store detail")
        with pytest.raises(ValueError, match="HTTPS request failed closed") as store_outage:
            remote_client.fetch_and_compare_remote_head(
                bundle["registry"], endpoint=REMOTE_FENCE_ENDPOINT,
                service_id=REMOTE_FENCE_SERVICE,
                trusted_service_keys=bundle["service_roster"],
            )
        assert "private synthetic store detail" not in str(store_outage.value)

    with pytest.raises(ValueError, match="HTTPS request failed closed"):
        remote_client.fetch_and_compare_remote_head(
            bundle["registry"], endpoint=REMOTE_FENCE_ENDPOINT,
            service_id=REMOTE_FENCE_SERVICE,
            trusted_service_keys=bundle["service_roster"],
        )

    after = bundle["registry"].compare_local(checked_on=NOW)
    nonces = [
        parse_qs(urlsplit(path).query, strict_parsing=True)["nonce"][0]
        for path in paths
    ]
    assert len(paths) == 3
    assert len(set(nonces)) == len(nonces)
    assert before.authority_sequence == after.authority_sequence
    assert before.fence_sha256 == after.fence_sha256
    assert store.requested_packets == [
        bundle["case"]["packet"].declaration_sha256,
    ] * 3


def test_remote_head_service_rejects_bad_wire_scope_and_store_failure(tmp_path):
    bundle = prepared_remote_registry(tmp_path)
    store = _InMemoryRemoteHeadStore(remote_head_record(bundle))
    responder = remote_head_responder(bundle, store)
    valid = remote_head_request(bundle)
    malformed = (
        replace(valid, method="POST"),
        replace(valid, path="/other"),
        replace(valid, accept="text/plain"),
        replace(valid, query_string=valid.query_string + "&nonce=" + REMOTE_NONCE),
        replace(valid, query_string=valid.query_string + "&extra=1"),
        replace(valid, query_string=valid.query_string.replace("nonce=", "nonce=%")),
        replace(valid, query_string="&".join(reversed(valid.query_string.split("&")))),
        replace(valid, query_string=valid.query_string + "&packet_sha256=" + "f" * 64),
    )
    for request in malformed:
        response = responder.respond(request)
        assert response.status_code in {400, 404, 405, 406}
        assert response.body == b""
        assert REMOTE_NONCE.encode() not in response.body
        if request.method == "POST":
            assert response.headers["Allow"] == "GET"
    assert store.requested_packets == []

    wrong_scope_store = _InMemoryRemoteHeadStore(remote_head_record(bundle))
    wrong_scope = remote_head_responder(bundle, wrong_scope_store).respond(
        remote_head_request(bundle, packet_sha256="f" * 64)
    )
    assert wrong_scope.status_code == 404
    assert wrong_scope.body == b""

    missing = remote_head_responder(
        bundle, _InMemoryRemoteHeadStore()
    ).respond(valid)
    assert missing.status_code == 404
    invalid_record = _InMemoryRemoteHeadStore(
        remote_head_record(bundle, authority_sequence=True)
    )
    corrupt = remote_head_responder(bundle, invalid_record).respond(valid)
    assert corrupt.status_code == 503
    assert corrupt.body == b""

    failed_store = _InMemoryRemoteHeadStore(
        failure=RemoteFenceHeadStoreError("private store detail")
    )
    unavailable = remote_head_responder(bundle, failed_store).respond(valid)
    assert unavailable.status_code == 503
    assert unavailable.body == b""
    assert b"private store detail" not in unavailable.body


def test_remote_head_service_binds_nonce_and_snapshot_scope(tmp_path):
    bundle = prepared_remote_registry(tmp_path)
    store = _InMemoryRemoteHeadStore(remote_head_record(bundle))
    responder = remote_head_responder(bundle, store)
    challenged = responder.respond(remote_head_request(bundle, nonce="c" * 64))
    assert challenged.status_code == 200
    with pytest.raises(ValueError, match="wrong service, signer, challenge or packet"):
        remote_client.verify_challenged_remote_head(
            bundle["registry"], challenged.body,
            requested_nonce_hex=REMOTE_NONCE,
            service_id=REMOTE_FENCE_SERVICE,
            endpoint=REMOTE_FENCE_ENDPOINT,
            trusted_service_keys=bundle["service_roster"],
            checked_at=REMOTE_TIME,
        )

    wrong_snapshot_store = _InMemoryRemoteHeadStore(
        remote_head_record(bundle, snapshot_sha256="f" * 64)
    )
    wrong_snapshot = remote_head_responder(bundle, wrong_snapshot_store).respond(
        remote_head_request(bundle)
    )
    assert wrong_snapshot.status_code == 200
    with pytest.raises(ValueError, match="wrong service, signer, challenge or packet"):
        remote_client.verify_challenged_remote_head(
            bundle["registry"], wrong_snapshot.body,
            requested_nonce_hex=REMOTE_NONCE,
            service_id=REMOTE_FENCE_SERVICE,
            endpoint=REMOTE_FENCE_ENDPOINT,
            trusted_service_keys=bundle["service_roster"],
            checked_at=REMOTE_TIME,
        )


def test_remote_head_service_enforces_distinct_keys_and_bounded_clock(tmp_path):
    bundle = prepared_remote_registry(tmp_path)
    store = _InMemoryRemoteHeadStore(remote_head_record(bundle))
    authority_id, authority_key = next(iter(bundle["registry"]._fence_keys.items()))
    with pytest.raises(ValueError, match="must be distinct"):
        remote_head_responder(
            bundle, store,
            signing_key=bundle["authority"],
            service_key_id=authority_id,
        )
    with pytest.raises(ValueError, match="must be distinct"):
        remote_head_responder(bundle, store, service_key_id=authority_id)
    with pytest.raises(ValueError, match="validity interval"):
        remote_head_responder(bundle, store, ttl_seconds=121)
    with pytest.raises(ValueError, match="validity interval"):
        remote_head_responder(bundle, store, ttl_seconds=True)

    bad_clock = remote_head_responder(bundle, store, clock=lambda: datetime.now())
    assert bad_clock.respond(remote_head_request(bundle)).status_code == 503
    assert authority_key != bundle["service_roster"][REMOTE_FENCE_KEY_ID]


def test_remote_head_service_translates_typed_clock_failure_without_leaking(tmp_path):
    bundle = prepared_remote_registry(tmp_path)
    private_detail = "private clock adapter detail"

    def failed_clock():
        raise RemoteFenceHeadClockError(private_detail)

    responder = remote_head_responder(
        bundle,
        _InMemoryRemoteHeadStore(remote_head_record(bundle)),
        clock=failed_clock,
    )

    response = responder.respond(remote_head_request(bundle))

    assert response.status_code == 503
    assert response.body == b""
    assert response.headers["Content-Length"] == "0"
    assert private_detail.encode() not in response.body


def test_remote_head_service_propagates_unexpected_adapter_programming_errors(
    tmp_path,
):
    bundle = prepared_remote_registry(tmp_path)

    def broken_clock():
        raise RuntimeError("clock programming bug")

    unexpected_clock = remote_head_responder(
        bundle,
        _InMemoryRemoteHeadStore(remote_head_record(bundle)),
        clock=broken_clock,
    )
    with pytest.raises(RuntimeError, match="clock programming bug"):
        unexpected_clock.respond(remote_head_request(bundle))

    unexpected_store = remote_head_responder(
        bundle,
        _InMemoryRemoteHeadStore(
            failure=RuntimeError("store programming bug")
        ),
    )
    with pytest.raises(RuntimeError, match="store programming bug"):
        unexpected_store.respond(remote_head_request(bundle))


def test_remote_challenged_head_matches_signed_local_heads_without_permissions(tmp_path):
    bundle = prepared_remote_registry(tmp_path)
    signed = make_signed_remote_head(bundle)
    before = bundle["registry"].head(checked_on=NOW)
    result = check_remote_head(bundle, signed)
    assert result.authority_sequence == 1
    assert result.current_fence_sha256 == before.fence_sha256
    assert bundle["registry"].head(checked_on=NOW) == before
    assert result.receipt()["authentication"] == "nonce_bound_configured_service_key"
    assert result.receipt()["independent_authority_status"] == (
        "not_established_by_this_client"
    )
    assert result.receipt()["publication_authorized"] is False
    assert result.receipt()["ingestion_authorized"] is False
    assert result.receipt()["forecast_eligible"] is False
    for sensitive in ("PRIVATE-SERIES", "OPERATOR_001", REMOTE_NONCE):
        assert sensitive not in str(result.receipt())


def test_remote_response_replay_wrong_nonce_and_signature_tampering_fail(tmp_path):
    bundle = prepared_remote_registry(tmp_path)
    signed = make_signed_remote_head(bundle)
    with pytest.raises(ValueError, match="wrong service, signer, challenge or packet"):
        check_remote_head(bundle, signed, nonce="c" * 64)
    forged = replace(signed, fence_sha256="f" * 64)
    with pytest.raises(ValueError, match="signature invalid"):
        check_remote_head(bundle, forged)
    with pytest.raises(ValueError, match="wrong service, signer, challenge or packet"):
        check_remote_head(bundle, replace(signed, packet_sha256="f" * 64))
    with pytest.raises(ValueError, match="wrong service, signer, challenge or packet"):
        check_remote_head(bundle, signed, service_id="ANOTHER_SERVICE_001")
    with pytest.raises(ValueError, match="wrong service, signer, challenge or packet"):
        check_remote_head(bundle, signed, endpoint=(
            "https://another-authority.example.org/v1/integrated-fence/head"
        ))
    with pytest.raises(ValueError, match="signature invalid"):
        _, wrong_public = keypair()
        check_remote_head(bundle, signed, trusted={REMOTE_FENCE_KEY_ID: wrong_public})


def test_remote_response_clock_interval_missing_fields_and_canonical_json(tmp_path):
    bundle = prepared_remote_registry(tmp_path)
    valid = make_signed_remote_head(bundle)
    with pytest.raises(ValueError, match="not yet valid or expired"):
        check_remote_head(bundle, valid, checked_at=REMOTE_TIME - timedelta(seconds=1))
    with pytest.raises(ValueError, match="not yet valid or expired"):
        check_remote_head(bundle, valid, checked_at=REMOTE_TIME + timedelta(seconds=71))
    with pytest.raises(ValueError, match="validity interval"):
        draft = replace(
            valid,
            expires_at_utc=(REMOTE_TIME + timedelta(seconds=121)).strftime(
                "%Y-%m-%dT%H:%M:%SZ"
            ),
        )
        remote_client._canonical_remote_message(draft)
    with pytest.raises(ValueError, match="UTC-second"):
        remote_client._canonical_remote_message(
            replace(valid, issued_at_utc="2026-11-21T12:00:00+00:00")
        )
    with pytest.raises(ValueError, match="challenge or UTC clock"):
        check_remote_head(bundle, valid, checked_at=NOW)
    encoded = remote_client._signed_wire(valid)
    with pytest.raises(ValueError, match="canonical"):
        remote_client._parse_signed_response(b" " + encoded)
    with pytest.raises(ValueError, match="duplicate"):
        remote_client._parse_signed_response(
            encoded[:-1] + b',"nonce_hex":"' + REMOTE_NONCE.encode() + b'"}'
        )
    with pytest.raises(ValueError, match="missing or extra"):
        remote_client._parse_signed_response(b"{}")
    with pytest.raises(ValueError, match="bounded size"):
        remote_client._parse_signed_response(b"x" * 4097)
    with pytest.raises(ValueError, match="missing or extra"):
        remote_client._parse_signed_response(
            b'{"status":"ok"}'
        )


def test_remote_head_distinct_service_keys_and_fixed_https_path_required(tmp_path):
    bundle = prepared_remote_registry(tmp_path)
    signed = make_signed_remote_head(bundle)
    for endpoint in (
        "http://head-authority.example.org/v1/integrated-fence/head",
        "https://head-authority.example.org/elsewhere",
        "https://user:password@head-authority.example.org/v1/integrated-fence/head",
        "https://127.0.0.1/v1/integrated-fence/head",
        "https://localhost/v1/integrated-fence/head",
        "https://head-authority.example.org:8443/v1/integrated-fence/head",
        "https://head-authority.example.org/v1/integrated-fence/head?x=y",
        "https://head-authority.example.org/v1/integrated-fence/head#fragment",
    ):
        with pytest.raises(ValueError, match="HTTPS|IP literal"):
            remote_client._valid_endpoint(endpoint)
    assert remote_client._NoRedirect().redirect_request(
        None, None, 302, "Found", None, "https://wrong.example.org/"
    ) is None
    auth_public = bundle["registry"]._fence_keys["INDEPENDENT_FENCE_001"]
    witness_public = bundle["registry"]._witness_keys["FENCE_WITNESS_001"]
    with pytest.raises(ValueError, match="role must differ"):
        check_remote_head(
            bundle, signed, trusted={REMOTE_FENCE_KEY_ID: auth_public}
        )
    with pytest.raises(ValueError, match="role must differ"):
        check_remote_head(
            bundle, signed, trusted={REMOTE_FENCE_KEY_ID: witness_public}
        )
    with pytest.raises(ValueError, match="public-key configuration"):
        check_remote_head(
            bundle, signed,
            trusted={REMOTE_FENCE_KEY_ID: bundle["service_roster"][REMOTE_FENCE_KEY_ID],
                     "ANOTHER_SERVICE_KEY": bundle["service_roster"][REMOTE_FENCE_KEY_ID]},
        )


def test_remote_signed_head_detects_two_file_restore_with_newer_remote_reply(tmp_path):
    bundle = prepared_remote_registry(tmp_path)
    case = bundle["case"]
    registry = bundle["registry"]
    old_governed = tmp_path / "remote-test-old-governed.db"
    old_registry = tmp_path / "remote-test-old-registry.db"
    shutil.copyfile(case["path"], old_governed)
    shutil.copyfile(registry._path, old_registry)
    revoke(case, bundle["enrolled"])
    second_fence = signed_integrated_fence(
        case, bundle["authority"], authority_sequence=2
    )
    registry.append(
        dual_fence_link(
            second_fence, 1, _fence_sha256(bundle["first_fence"]),
            bundle["witness1"], bundle["witness2"],
        ),
        expected_authority_sequence=1,
        expected_fence_sha256=_fence_sha256(bundle["first_fence"]),
        checked_on=NOW,
    )
    newer_remote_reply = make_signed_remote_head(bundle)
    assert check_remote_head(bundle, newer_remote_reply).authority_sequence == 2
    shutil.copyfile(old_governed, case["path"])
    shutil.copyfile(old_registry, registry._path)
    restored = local_fence_registry(
        case, registry._fence_keys, registry._witness_keys,
    )
    bundle["registry"] = restored
    # A genuine outside signer that still reports sequence 2 detects paired rollback.
    with pytest.raises(ValueError, match="remote signed current head differs"):
        check_remote_head(bundle, newer_remote_reply)
    # A malicious/stale remote signer can freshly sign an old head: NOT a proof.
    old_signed = make_signed_remote_head(bundle)
    assert check_remote_head(bundle, old_signed).authority_sequence == 1


def test_remote_https_fetch_uses_fresh_nonce_and_never_calls_real_network(
    tmp_path, monkeypatch,
):
    bundle = prepared_remote_registry(tmp_path)
    seen = []

    def fake_read(endpoint, nonce, packet_sha256):
        seen.append((endpoint, nonce, packet_sha256))
        assert endpoint == REMOTE_FENCE_ENDPOINT
        assert nonce == REMOTE_NONCE
        assert packet_sha256 == bundle['case']['packet'].declaration_sha256
        return remote_client._signed_wire(
            make_signed_remote_head(
                bundle, nonce=nonce, at=REMOTE_TIME
            )
        )
    # Keep the local current-head check and fake signed response on one fixed
    # instant; the persisted local fence has a seven-day fixture lifetime.
    monkeypatch.setattr(remote_client, "_local_utc_now", lambda: REMOTE_TIME)
    monkeypatch.setattr(remote_client.secrets, "token_hex", lambda n: REMOTE_NONCE)
    monkeypatch.setattr(remote_client, "_https_read", fake_read)
    result = remote_client.fetch_and_compare_remote_head(
        bundle["registry"], endpoint=REMOTE_FENCE_ENDPOINT,
        service_id=REMOTE_FENCE_SERVICE,
        trusted_service_keys=bundle["service_roster"],
    )
    assert result.authority_sequence == 1
    assert seen == [(
        REMOTE_FENCE_ENDPOINT, REMOTE_NONCE,
        bundle["case"]["packet"].declaration_sha256,
    )]
    monkeypatch.setattr(remote_client, "_https_read", lambda *_: (_ for _ in ()).throw(
        ValueError("remote head HTTPS request failed closed")
    ))
    with pytest.raises(ValueError, match="failed closed"):
        remote_client.fetch_and_compare_remote_head(
            bundle["registry"], endpoint=REMOTE_FENCE_ENDPOINT,
            service_id=REMOTE_FENCE_SERVICE,
            trusted_service_keys=bundle["service_roster"],
        )


def test_remote_https_transport_enforces_timeout_mime_bytes_and_no_redirects(
    tmp_path, monkeypatch,
):
    bundle = prepared_remote_registry(tmp_path)
    reply = remote_client._signed_wire(make_signed_remote_head(bundle))
    packet_hash = bundle["case"]["packet"].declaration_sha256
    response = {"status": 200, "mime": "application/json", "body": reply}
    requests_seen = []

    class FakeResponse:
        @property
        def status(self):
            return response["status"]

        @property
        def headers(self):
            class Headers:
                def get_content_type(self):
                    return response["mime"]
            return Headers()

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return None

        def read(self, max_bytes):
            assert max_bytes == 4097
            return response["body"]

    class FakeOpener:
        def open(self, request, timeout):
            requests_seen.append(request)
            assert timeout == 3.0
            assert request.full_url == (
                f"{REMOTE_FENCE_ENDPOINT}?nonce={REMOTE_NONCE}"
                f"&packet_sha256={packet_hash}"
            )
            assert request.get_method() == "GET"
            assert request.get_header("Accept") == "application/json"
            return FakeResponse()

    def fake_opener(*handlers):
        assert any(isinstance(h, remote_client._NoRedirect) for h in handlers)
        assert any(
            isinstance(h, remote_client.urllib.request.HTTPSHandler)
            for h in handlers
        )
        assert any(
            isinstance(h, remote_client.urllib.request.ProxyHandler)
            for h in handlers
        )
        return FakeOpener()

    monkeypatch.setattr(remote_client.urllib.request, "build_opener", fake_opener)
    assert remote_client._https_read(
        REMOTE_FENCE_ENDPOINT, REMOTE_NONCE, packet_hash,
    ) == reply
    assert len(requests_seen) == 1
    response["mime"] = "text/plain"
    with pytest.raises(ValueError, match="HTTP status or type"):
        remote_client._https_read(REMOTE_FENCE_ENDPOINT, REMOTE_NONCE, packet_hash)
    response["mime"] = "application/json"
    response["status"] = 302
    with pytest.raises(ValueError, match="HTTP status or type"):
        remote_client._https_read(REMOTE_FENCE_ENDPOINT, REMOTE_NONCE, packet_hash)
    response["status"] = 200
    response["body"] = b"x" * 4097
    with pytest.raises(ValueError, match="byte budget"):
        remote_client._https_read(REMOTE_FENCE_ENDPOINT, REMOTE_NONCE, packet_hash)

    class OfflineOpener:
        def open(self, request, timeout):
            raise remote_client.urllib.error.URLError("private network failure")

    monkeypatch.setattr(
        remote_client.urllib.request, "build_opener",
        lambda *handlers: OfflineOpener(),
    )
    with pytest.raises(ValueError, match="failed closed"):
        remote_client._https_read(REMOTE_FENCE_ENDPOINT, REMOTE_NONCE, packet_hash)
