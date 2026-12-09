import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HISTORY = ROOT / ".test_runtime" / "allure-history"
BUILD_FILE = ROOT / ".test_runtime" / "build-number"


def build_report(report_dir, mode):
    report_dir = Path(report_dir).resolve()

    results = report_dir / "allure-results"
    report = report_dir / "allure-report"

    if not list(results.glob("*-result.json")):
        raise RuntimeError("No Allure results found")

    if not shutil.which("allure"):
        raise RuntimeError("Allure CLI is not installed")

    HISTORY.parent.mkdir(parents=True, exist_ok=True)

    build = (
        int(BUILD_FILE.read_text().strip()) + 1
        if BUILD_FILE.exists()
        else 1
    )

    env = os.environ.copy()

    env.update({
        "ALLURE_RESULTS_DIR": str(results),
        "ALLURE_REPORT_DIR": str(report),
        "EXECUTION_MODE": mode,
        "BUILD_ORDER": str(build),
        "BUILD_NAME": f"RDR2 Bank | {mode} | Build {build}",
    })

    if HISTORY.is_dir():
        shutil.copytree(
            HISTORY,
            results / "history",
            dirs_exist_ok=True
        )

    for script in [
        "report_metadata.py",
        "organize_results.py"
    ]:
        subprocess.run(
            [sys.executable, str(ROOT / "reporting" / script)],
            cwd=ROOT,
            env=env,
            check=True
        )

    subprocess.run(
        [
            "allure", "generate", str(results),
            "--clean", "-o", str(report)
        ],
        cwd=ROOT,
        env=env,
        check=True
    )

    subprocess.run(
        [
            sys.executable,
            str(ROOT / "reporting" / "customize_allure.py")
        ],
        cwd=ROOT,
        env=env,
        check=True
    )

    if (report / "history").is_dir():
        shutil.copytree(
            report / "history",
            HISTORY,
            dirs_exist_ok=True
        )

    BUILD_FILE.write_text(str(build))

    print("\nPASS: Cinematic Allure report generated")
    print("Build number:", build)
    print("Report:", report)

    return report
