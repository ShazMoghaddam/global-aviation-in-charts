"""Draw the README banner and the GitHub social preview in the Departures style.

    python report/images.py

Both are HTML pages built from the real headline numbers, rendered to PNG with headless
Chrome or Chromium so the fonts look the same everywhere. Needs Chrome on the PATH (set
CHROME to its path if it is not found). Run it again when the headline numbers change.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from aviation import site  # noqa: E402
from aviation.config import ROOT  # noqa: E402

FONTS = (ROOT / "report" / "assets" / "fonts").as_uri()


def cells(text: str, cls: str = "") -> str:
    words = []
    for word in text.upper().split(" "):
        words.append('<span class="w">' + "".join(f"<i>{c}</i>" for c in word) + "</span>")
    return f'<span class="flaps {cls}">' + "".join(words) + "</span>"


STYLE = """
@font-face { font-family: B; src: url("FONTS/BebasNeue-400.woff2"); }
@font-face { font-family: M; src: url("FONTS/IBMPlexMono-500.woff2"); font-weight: 500; }
@font-face { font-family: S; src: url("FONTS/IBMPlexSans-400.woff2"); }
* { box-sizing: border-box; margin: 0; }
body { background: #070707; color: #f4efe6; overflow: hidden; position: relative; font-family: S; }
.k { font: 500 14px/1 M; letter-spacing: .24em; color: #ffcd00; }
.flaps { display: inline-flex; flex-wrap: wrap; column-gap: .32em; row-gap: 6px; }
.w { display: inline-flex; gap: 4px; }
.flaps i { font-style: normal; display: inline-grid; place-items: center; min-width: .72em; padding: .08em .06em 0; border-radius: 4px; background: linear-gradient(#1b1b1b 0 49%, #0e0e0e 49% 51%, #1b1b1b 51%); }
.y i { color: #ffcd00; }
h1 { font-family: B; font-weight: 400; letter-spacing: .03em; }
h1 .l { display: block; margin-bottom: 7px; }
.s .flaps { font: 400 34px/1 B; }
.s p { font: 400 14px/1.35 S; color: #bdb7ac; margin-top: 7px; }
table { border-collapse: collapse; font: 500 15px/1 M; letter-spacing: .08em; width: 100%; }
th { text-align: left; font: 500 11px/1 M; letter-spacing: .2em; color: #ffcd00; padding: 0 0 12px; border-bottom: 1px solid #262626; }
td { padding: 13px 0; border-bottom: 1px solid #1c1c1c; }
td.n { color: #ffcd00; width: 46px; }
.by { position: absolute; font: 500 13px/1.45 M; letter-spacing: .14em; color: #f4efe6; z-index: 2; }
.by span { color: #9a948a; }
.tri { position: absolute; right: 0; bottom: 0; width: 61%; background: #4d8bff; clip-path: polygon(100% 0, 100% 100%, 0 100%); }
"""


def stats() -> list[tuple[str, str]]:
    return [
        (site.fact(1, "world_pax_2019").replace(" billion", " BN"), "passengers in 2019"),
        (f"+{site.fact(8, 'co2_growth')}", "aviation CO2 since 1995"),
        (site.fact(10, "central_to").replace(" billion", " BN"), "passengers forecast for 2035"),
    ]


def social_preview() -> str:
    """1280 x 640: the title and stats on the left, the chapters on the right."""
    stat_html = "".join(
        f'<div class="s" style="flex:1;padding:14px 16px;border-right:1px solid #262626">{cells(v, "y")}<p>{label}</p></div>'
        for v, label in stats()
    )
    rows = "".join(
        f'<tr><td class="n">{p.number:02d}</td><td>{p.title.upper()}</td></tr>'
        for p in site.pages()[:6]
    )
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{STYLE.replace("FONTS", FONTS)}
body {{ width: 1280px; height: 640px; }}
.left {{ position: absolute; left: 60px; top: 52px; width: 640px; }}
h1 {{ font-size: 82px; line-height: 1; margin-top: 20px; }}
.stats {{ display: flex; margin-top: 26px; border: 1px solid #262626; border-radius: 10px; overflow: hidden; }}
.right {{ position: absolute; right: 60px; top: 92px; width: 400px; }}
.by {{ left: 60px; bottom: 34px; }}
.tri {{ height: 130px; }}
</style></head><body>
<div class="left">
  <p class="k">DEPARTURES · 1995 TO 2045</p>
  <h1><span class="l">{cells("Global")}</span><span class="l">{cells("aviation")}</span><span class="l">{cells("in charts", "y")}</span></h1>
  <div class="stats">{stat_html}</div>
</div>
<div class="right"><table><tr><th colspan="2">CHAPTERS</th></tr>{rows}</table></div>
<div class="tri"></div>
<p class="by">SHAZ MOGHADDAM · LONDON<br><span>SHAZMOGHADDAM.GITHUB.IO</span></p>
</body></html>"""


def banner() -> str:
    """1280 x 420: the title on the left, the three numbers stacked on the right."""
    stat_html = "".join(
        f'<div class="s" style="padding:12px 0;border-bottom:1px solid #1c1c1c;display:flex;align-items:center;gap:18px">'
        f'{cells(v, "y")}<p style="margin:0">{label}</p></div>'
        for v, label in stats()
    )
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{STYLE.replace("FONTS", FONTS)}
body {{ width: 1280px; height: 420px; }}
.left {{ position: absolute; left: 56px; top: 44px; width: 760px; }}
h1 {{ font-size: 66px; line-height: 1; margin-top: 18px; }}
.right {{ position: absolute; right: 56px; top: 64px; width: 380px; }}
.s .flaps {{ font-size: 30px; min-width: 132px; }}
.by {{ left: 56px; bottom: 28px; }}
.tri {{ height: 96px; }}
</style></head><body>
<div class="left">
  <p class="k">DEPARTURES · 1995 TO 2045</p>
  <h1><span class="l">{cells("Global aviation")}</span><span class="l">{cells("in charts", "y")}</span></h1>
</div>
<div class="right">{stat_html}</div>
<div class="tri"></div>
<p class="by">SHAZ MOGHADDAM · LONDON<br><span>SHAZMOGHADDAM.GITHUB.IO</span></p>
</body></html>"""


def chrome() -> str:
    for name in (
        os.environ.get("CHROME"),
        "google-chrome",
        "chromium",
        "chromium-browser",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ):
        if name and (shutil.which(name) or Path(name).exists()):
            return shutil.which(name) or name
    raise SystemExit("Chrome or Chromium not found; set CHROME to its path.")


def render(html: str, out: Path, width: int, height: int) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "page.html"
        src.write_text(html, encoding="utf-8")
        subprocess.run(
            [
                chrome(),
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                "--no-sandbox",
                f"--window-size={width},{height}",
                "--virtual-time-budget=3000",
                f"--screenshot={out}",
                src.as_uri(),
            ],
            check=True,
            capture_output=True,
        )
    print(f"wrote {out.relative_to(ROOT)}")


def main() -> None:
    render(social_preview(), ROOT / "docs" / "social-preview.png", 1280, 640)
    render(banner(), ROOT / "assets" / "banner.png", 1280, 420)


if __name__ == "__main__":
    main()
