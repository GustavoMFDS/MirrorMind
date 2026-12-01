"""Run the frozen offline synthetic maintenance study; JSON on stdout only."""
from __future__ import annotations

import argparse
import sys

from mirrormind.domains.maintenance.workflow import report_bytes


def main(argv: list[str] | None = None) -> int:
    """No input paths, seeds, thresholds, data acquisition or action interfaces."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args(argv)
    sys.stdout.buffer.write(report_bytes())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
