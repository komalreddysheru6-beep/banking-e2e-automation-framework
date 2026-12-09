from pathlib import Path
import shutil
import re

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "allure-report"
INDEX = REPORT / "index.html"

if not INDEX.is_file():
    raise SystemExit("ERROR: Generate Allure report first")

assets = [
    "rdr2_theme.css",
    "rdr2_logo.svg",
    "rdr2_banner.svg",
    "rdr2_dashboard.js"
]

for asset in assets:
    shutil.copy2(ROOT / "reporting" / asset, REPORT / asset)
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
    r'<script\b[^>]*src=["\']rdr2_dashboard\.js["\'][^>]*>\s*</script>',
    "",
    html
)

custom_assets = """
<link rel="stylesheet" href="rdr2_theme.css">
<link rel="icon" type="image/svg+xml" href="rdr2_logo.svg">
<script defer src="rdr2_dashboard.js"></script>
"""

html = html.replace(
    "</head>",
    custom_assets + "\n</head>",
    1
)

INDEX.write_text(html, encoding="utf-8")

print("PASS: Custom browser title")
print("PASS: Original favicon removed")
print("PASS: RDR2 favicon installed")
print("PASS: Dashboard customization installed")
print("PASS: Report data preserved")

wallpaper_source = ROOT / "reporting" / "assets" / "wallpapers"
wallpaper_target = REPORT / "wallpapers"

wallpaper_target.mkdir(exist_ok=True)

for name in [
    "arthur_03.jpg",
    "arthur_04.jpg",
    "arthur_05.jpg",
    "arthur_06.png"
]:
    source = wallpaper_source / name

    if not source.is_file():
        raise SystemExit(f"Missing wallpaper: {name}")

    shutil.copy2(source, wallpaper_target / name)

    print(f"PASS: {name}")

html = INDEX.read_text(encoding="utf-8")

for asset in [
    "rdr2_wallpapers.js",
    "rdr2_loading.js"
]:
    shutil.copy2(ROOT / "reporting" / asset, REPORT / asset)

    tag = f'<script defer src="{asset}"></script>'

    if tag not in html:
        html = html.replace(
            "</head>",
            tag + "\n</head>",
            1
        )

INDEX.write_text(html, encoding="utf-8")

print("PASS: Four cinematic wallpapers installed")
print("PASS: Automatic wallpaper rotation installed")
print("PASS: RDR2 loading screen installed")
