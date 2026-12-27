"""Automated script to run tests with coverage reporting and generate API docs.

Outputs:
    - coverage_report/index.html   (Interactive HTML code coverage report)
    - coverage_report/summary.txt  (Plain-text coverage summary)
    - docs/api/*.html              (Auto-generated HTML documentation for all modules)
"""

from __future__ import annotations
import os
import subprocess
import sys
from pathlib import Path


def run_command(cmd: list[str], description: str) -> None:
    """Runs a shell command and prints a clear status header."""
    print(f"\n=== {description} ===")
    print("Command:", " ".join(cmd))
    result = subprocess.run(cmd, check=False)
    if result.returncode != 0:
        print(f"WARNING: Command exited with code {result.returncode}.")
        sys.exit(result.returncode)


def generate_coverage_reports() -> None:
    """Runs the full unittest suite under coverage.py and exports HTML + TXT reports."""
    report_dir = Path("coverage_report")
    report_dir.mkdir(parents=True, exist_ok=True)

    run_command(
        [sys.executable, "-m", "coverage", "run", "-m", "unittest", "discover", "-s", "tests", "-v"],
        "Running unit & integration tests with coverage",
    )

    # Save plain-text summary
    print("\n=== Generating text coverage summary ===")
    with open(report_dir / "summary.txt", "w", encoding="utf-8") as summary_file:
        proc = subprocess.run(
            [sys.executable, "-m", "coverage", "report", "-m"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            check=False,
        )
        print(proc.stdout)
        summary_file.write(proc.stdout)

    # Generate HTML report
    run_command(
        [sys.executable, "-m", "coverage", "html", "-d", str(report_dir)],
        "Generating HTML coverage report in coverage_report/",
    )

    if proc.returncode != 0:
        print("ERROR: Code coverage did not meet the required threshold in .coveragerc.")
        sys.exit(proc.returncode)


def generate_api_docs() -> None:
    """Generates HTML documentation for all modules inside src/ using Python's pydoc."""
    docs_dir = Path("docs") / "api"
    docs_dir.mkdir(parents=True, exist_ok=True)

    modules = [
        "src.maths_framework.complex_num",
        "src.maths_framework.linear_algebra",
        "src.maths_framework.pde_solver",
        "src.maths_framework.distributions",
        "src.services.models",
        "src.services.validators",
        "src.services.simulation_service",
        "src.gui.canvas_renderer",
        "src.gui.main_window",
    ]

    print("\n=== Generating API HTML documentation in docs/api/ ===")
    cwd = os.getcwd()
    try:
        os.chdir(docs_dir)
        for mod in modules:
            env = os.environ.copy()
            env["PYTHONPATH"] = cwd
            subprocess.run([sys.executable, "-m", "pydoc", "-w", mod], env=env, check=True)
            print(f"  Generated: docs/api/{mod}.html")
    finally:
        os.chdir(cwd)


def main() -> None:
    """Executes coverage verification and API documentation generation."""
    generate_coverage_reports()
    generate_api_docs()
    print("\nALL DONE! Reports saved in 'coverage_report/' and 'docs/api/'.")


if __name__ == "__main__":
    main()