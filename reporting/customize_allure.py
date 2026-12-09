import os
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "reporting"

REPORT = Path(
    os.getenv("ALLURE_REPORT_DIR", str(ROOT / "allure-report"))
).resolve()

INDEX = REPORT / "index.html"

if not INDEX.is_file():
    raise SystemExit("ERROR: Generate Allure report first")

assets = [
    "rdr2_theme.css",
    "rdr2_logo.svg",
    "rdr2_banner.svg",
    "rdr2_dashboard.js",
]

for asset in assets:
    shutil.copy2(SOURCE / asset, REPORT / asset)
    print(f"PASS: {asset}")

html = INDEX.read_text(encoding="utf-8")

html = re.sub(
    r"<title>.*?</title>",
    "<title>RDR2 Bank | Automation Command Center</title>",
    html,
    flags=re.DOTALL | re.IGNORECASE
)

html = re.sub(
    r'<link\b[^>]*\brel=["\'](?:shortcut )?icon["\'][^>]*>',
    "",
    html,
    flags=re.IGNORECASE
)

html = re.sub(
    r'<link\b[^>]*href=["\']rdr2_theme\.css["\'][^>]*>',
    "",
    html
)

html = re.sub(
    r'<script\b[^>]*src=["\']rdr2_(?:dashboard|wallpapers|loading)\.js["\'][^>]*>\s*</script>',
    "",
    html
)

tags = [
    '<link rel="stylesheet" href="rdr2_theme.css">',
    '<link rel="icon" type="image/svg+xml" href="rdr2_logo.svg">',
    '<script defer src="rdr2_dashboard.js"></script>',
]

wallpaper_source = SOURCE / "assets" / "wallpapers"
wallpaper_target = REPORT / "wallpapers"

names = [
    "arthur_03.jpg",
    "arthur_04.jpg",
    "arthur_05.jpg",
    "arthur_06.png",
]

if all((wallpaper_source / name).is_file() for name in names):

    wallpaper_target.mkdir(exist_ok=True)

    for name in names:
        shutil.copy2(
            wallpaper_source / name,
            wallpaper_target / name
        )

    for asset in [
        "rdr2_wallpapers.js",
        "rdr2_loading.js"
    ]:
        shutil.copy2(SOURCE / asset, REPORT / asset)
        tags.append(f'<script defer src="{asset}"></script>')

    print("PASS: Cinematic wallpapers and loading screen")

else:
    print("INFO: Optional wallpapers unavailable")
    print("PASS: Portable RDR2 theme enabled")

if "</head>" not in html:
    raise RuntimeError("Allure HTML head not found")

html = html.replace(
    "</head>",
    "\n".join(tags) + "\n</head>",
    1
)

INDEX.write_text(html, encoding="utf-8")

print("PASS: RDR2 dashboard customization installed")
print("PASS: Report data preserved")
