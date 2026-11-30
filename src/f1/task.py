import argparse
import subprocess
import sys

TASKS = {
    "test": [sys.executable, "-m", "pytest"],
    "lint": [sys.executable, "-m", "ruff", "check", "."],
    "format": [sys.executable, "-m", "ruff", "format", "."],
    "doc": [sys.executable, "-m", "mkdocs", "build", "--strict"],
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="task",
        description="Run common project tasks",
    )
    parser.add_argument("name", choices=TASKS)
    args = parser.parse_args(argv)
    return subprocess.run(TASKS[args.name], check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
