# Experimental structural residual prediction (P5-INT-01)

The explicit local entrypoint [fit_structural_residual](../../src/mirrormind/domains/retail/census_structural_residual.py)
accepts one to 97 observed three-axis binary states and an explicit
dictionary name. It has no API, default workflow or production caller.
It predicts the next state, not an intervention or a real-source forecast.

## Mathematics and data flow

Encode each ordered {-1,+1} triple as an integer 0..7 (positive bit = 1,
axis zero is the most significant bit). Enumerate eight parity functions,
including the zero mask; the expanded dictionary adds three pairwise AND
functions and majority-of-three. Ordered triples produce 512 or 1728 maps.
For each map f, count residual e = y XOR f(x) on observed transitions.
The joint residual family uses a Dirichlet prior of 1/8 per residual;
the independent family uses one Beta(1,1) per bit. Family prior odds are 1:1.
Parity-only maps have uniform prior; expanded maps allocate one half to
512 parity maps and one half to the 1216 extensions.

Let n be the observed transition count and c_e the residual histogram.
The joint evidence is product_e product_{k=0}^{c_e-1}(8k+1) / (8^n n!).
For bit a with count b_a, independent evidence is the product over axes of
b_a! (n-b_a)! / (n+1)!. The implementation removes the common denominators
using integer multipliers; the expanded prior uses integer weights 1216
and 512 respectively. For each next-state candidate, the joint predictive
probability is (8 c_e + 1)/(8(n+1)); the independent predictive is the
product of the three corresponding (b_a+1)/(n+2) or (n-b_a+1)/(n+2)
probabilities. Integrate both families and all maps, never select a MAP
or prune. Return exact Fractions, posterior joint-family mass and mass
on maps containing at least one nonlinear function. These are model
posterior summaries, not identified causal structure or physical strength.

## Boundaries and validation

Reject malformed tuples, boolean/float bits, invalid dictionary names and
oversize histories before fitting. No transitions gives uniform output;
the prior diagnostics are 1/2 joint and either 0 or 1/2 nonlinear.
The caller owns observation chronology, legal rights and availability.
Fixed last-state context cannot represent arbitrary lag2 dynamics.
The three-axis cap is intentional: no automatic dimensional expansion.
No additional dependency, storage, runtime integration, or promotion.

[Independent exact sequential tests](../../tests/unit/test_census_structural_residual.py)
compare all eight masses and posterior family diagnostics. Frozen P5-E
prototype fixture at seed 551101 covers 24, 48, and 96 transitions,
both dictionaries, with absolute tolerance 1e-12. Inputs are generated
synthetic states, not source records. Twenty focused tests passed;
the exact INT-01 local gate passed 1676 tests and six checks on 3746a202.

See [change request](changes/M1C_04_P5_STRUCTURAL_RESIDUAL.md),
[prior research record](https://github.com/GustavoMFDS/MirrorMind/issues/118#issuecomment-7263004499).
The retained local P5-A-F archive includes original/replay reports, not
independent empirical replication. The [multiscale learner](CENSUS_STRUCTURAL_MULTISCALE.md) and
[dictionary pool](CENSUS_DICTIONARY_POOL.md) compose this component.
Their native P5-F replay is recorded separately; review remains pending.

Evidence MM-STRRES-001: `test_exact_sequential_reference` checks exact synthetic PMF and family masses, not empirical performance or causal recovery.
