"""Build automation script for Desktop Pet application."""

import subprocess
import sys
import shutil
from pathlib import Path


def build_frontend() -> None:
    """Build the Vue3 frontend."""
    frontend_dir = Path("frontend")
    if not frontend_dir.exists():
        print("ERROR: frontend/ directory not found")
        sys.exit(1)

    print("=== Installing frontend dependencies ===")
    subprocess.run(["npm", "install"], cwd=str(frontend_dir), check=True, shell=True)

    print("=== Building frontend ===")
    subprocess.run(["npm", "run", "build"], cwd=str(frontend_dir), check=True, shell=True)

    dist_dir = frontend_dir / "dist"
    if not dist_dir.exists():
        print("ERROR: frontend/dist/ not created")
        sys.exit(1)

    print(f"Frontend built: {dist_dir}")


def build_exe() -> None:
    """Build the Windows executable with PyInstaller."""
    print("=== Building executable with PyInstaller ===")
    subprocess.run(
        [
            sys.executable,
            "-m",
            "PyInstaller",
            "build.spec",
            "--clean",
            "--noconfirm",
        ],
        check=True,
    )

    exe_path = Path("dist") / "DesktopPet.exe"
    if exe_path.exists():
        size_mb = exe_path.stat().st_size / (1024 * 1024)
        print(f"Executable built: {exe_path} ({size_mb:.1f} MB)")
    else:
        print("ERROR: Executable not found after build")
        sys.exit(1)


def run_tests() -> None:
    """Run the test suite."""
    print("=== Running tests ===")
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "--cov=backend", "--cov-report=term-missing", "-v"],
    )
    if result.returncode != 0:
        print("WARNING: Some tests failed")


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Build Desktop Pet application")
    parser.add_argument("--skip-tests", action="store_true", help="Skip test execution")
    parser.add_argument("--skip-frontend", action="store_true", help="Skip frontend build")
    parser.add_argument("--test-only", action="store_true", help="Only run tests")
    args = parser.parse_args()

    if args.test_only:
        run_tests()
        return

    if not args.skip_tests:
        run_tests()

    if not args.skip_frontend:
        build_frontend()

    build_exe()
    print("\n=== Build complete! ===")


if __name__ == "__main__":
    main()
