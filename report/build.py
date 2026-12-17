"""Build the report site into docs/: pages, charts, data tables and assets.

    python report/build.py

Run it after ``python findings/build.py``. Open docs/index.html to see the result, or serve
the folder with ``python -m http.server -d docs``.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from aviation import site  # noqa: E402
from aviation.config import ROOT  # noqa: E402


def main() -> None:
    written = site.write()
    print(f"wrote {len(written)} files into {site.DOCS.relative_to(ROOT)}/ and charts/")


if __name__ == "__main__":
    main()
