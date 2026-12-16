"""Build the findings: tables for the charts and the text of each chapter.

    python findings/build.py

Run it after ``python data/fetch.py``. It stops with a list of claims if the text says
something the data no longer supports.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from aviation.config import ROOT  # noqa: E402
from aviation.findings import report  # noqa: E402


def main() -> None:
    for path in report.write():
        print(f"wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
