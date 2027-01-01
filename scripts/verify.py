#!/usr/bin/env python3
"""Checks that the course exercises are healthy.

For every chapter it confirms two things:
  1. the reference solutions make all tests pass;
  2. the starter code makes every test class / test file fail
     (otherwise the exercise gives the learner nothing to do).

Usage:
    python3 scripts/verify.py                 # everything
    python3 scripts/verify.py java            # all Java chapters
    python3 scripts/verify.py java ch01 ch02  # selected Java chapters
    python3 scripts/verify.py python ch06     # selected Python chapters

Java is built in a temporary copy, so the check never touches java/target.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JAVA = ROOT / "java"
JAVA_SOLUTIONS = ROOT / "solutions" / "java"
PYTHON = ROOT / "python"


def java_chapters() -> list[str]:
    tests = JAVA / "src" / "test" / "java"
    return sorted(p.name for p in tests.iterdir() if p.is_dir()) if tests.exists() else []


def python_chapters() -> list[str]:
    tests = PYTHON / "tests"
    return sorted(p.name for p in tests.iterdir() if p.is_dir() and p.name.startswith("ch")) if tests.exists() else []


def assemble_java(workdir: Path, main_root: Path, chapters: list[str]) -> None:
    shutil.copy(JAVA / "pom.xml", workdir / "pom.xml")
    for chapter in chapters:
        src = main_root / "src" / "main" / "java" / chapter
        if src.exists():
            shutil.copytree(src, workdir / "src" / "main" / "java" / chapter)
        shutil.copytree(JAVA / "src" / "test" / "java" / chapter, workdir / "src" / "test" / "java" / chapter)
    for kind in ("main", "test"):
        resources = JAVA / "src" / kind / "resources"
        if resources.exists():
            shutil.copytree(resources, workdir / "src" / kind / "resources")


def run_java(main_root: Path, chapters: list[str]) -> tuple[dict[str, tuple[int, int]], str]:
    """Returns {test class: (tests run, failures + errors)} and the Maven output."""
    with tempfile.TemporaryDirectory(prefix="course-verify-") as tmp:
        workdir = Path(tmp)
        assemble_java(workdir, main_root, chapters)
        proc = subprocess.run(
            ["mvn", "-q", "-B", "test", "-Dmaven.test.failure.ignore=true"],
            cwd=workdir, capture_output=True, text=True,
        )
        results: dict[str, tuple[int, int]] = {}
        reports = workdir / "target" / "surefire-reports"
        if reports.exists():
            for report in reports.glob("TEST-*.xml"):
                suite = ET.parse(report).getroot()
                bad = int(suite.get("failures", 0)) + int(suite.get("errors", 0))
                results[suite.get("name", report.stem)] = (int(suite.get("tests", 0)), bad)
        return results, proc.stdout + proc.stderr


def verify_java(chapters: list[str]) -> bool:
    ok = True
    print(f"[java] solutions: {' '.join(chapters)}")
    results, output = run_java(JAVA_SOLUTIONS, chapters)
    if not results:
        print("  FAIL: no test results (compilation error?)\n" + output[-3000:])
        return False
    for name, (tests, bad) in sorted(results.items()):
        if bad:
            ok = False
            print(f"  FAIL: {name}: {bad} of {tests} tests fail against the solution")
    print(f"  {sum(t for t, _ in results.values())} tests in {len(results)} classes")

    print(f"[java] starters:  {' '.join(chapters)}")
    results, output = run_java(JAVA, chapters)
    if not results:
        print("  FAIL: no test results (starter does not compile?)\n" + output[-3000:])
        return False
    for name, (tests, bad) in sorted(results.items()):
        if not bad:
            ok = False
            print(f"  FAIL: {name}: passes against the starter, so there is nothing to solve")
    return ok


def pytest_run(target: Path, solutions: bool) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env.pop("SOLUTIONS", None)
    if solutions:
        env["SOLUTIONS"] = "1"
    venv_python = PYTHON / ".venv" / "bin" / "python"
    python = str(venv_python) if venv_python.exists() else sys.executable
    return subprocess.run(
        [python, "-m", "pytest", str(target), "-p", "no:cacheprovider"],
        cwd=PYTHON, capture_output=True, text=True, env=env,
    )


def verify_python(chapters: list[str]) -> bool:
    ok = True
    for chapter in chapters:
        folder = PYTHON / "tests" / chapter
        print(f"[python] {chapter}")
        proc = pytest_run(folder, solutions=True)
        if proc.returncode != 0:
            ok = False
            print("  FAIL: tests fail against the solution\n" + proc.stdout[-3000:])
        else:
            print("  solutions: " + proc.stdout.strip().splitlines()[-1])
        for test_file in sorted(folder.glob("test_*.py")):
            if pytest_run(test_file, solutions=False).returncode == 0:
                ok = False
                print(f"  FAIL: {test_file.name} passes against the starter, so there is nothing to solve")
    return ok


def main(argv: list[str]) -> int:
    target = argv[0] if argv else "all"
    selected = argv[1:]
    if target not in ("all", "java", "python"):
        print(__doc__)
        return 2
    ok = True
    if target in ("all", "java"):
        chapters = selected or java_chapters()
        if chapters:
            ok &= verify_java(chapters)
    if target in ("all", "python"):
        chapters = selected or python_chapters()
        if chapters:
            ok &= verify_python(chapters)
    print("OK" if ok else "PROBLEMS FOUND")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
