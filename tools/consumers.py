"""Install each tagged library in isolation and exercise its public API."""

import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
TAG = "v0.1.0"
REMOTE = f"github:bitznbrewz/ichor@{TAG}"


def examples():
    """Run the exact Blood examples from the guide, never arbitrary shell code."""
    guide = (ROOT / "docs/libraries.md").read_text(encoding="utf-8")
    examples = re.findall(r"```sh\n(blood pkg add .*?)blood pkg lock\n```\n\n```blood\n(.*?)```", guide, re.S)
    if len(examples) != 9:
        raise SystemExit("Expected nine installable examples in docs/libraries.md")
    for commands, code in examples:
        packages = []
        for line in commands.splitlines():
            match = re.fullmatch(rf"blood pkg add {re.escape(REMOTE)} --path pkg/([a-z]+) --name \1( --caps Fs)?", line)
            if not match or bool(match[2]) != (match[1] == "daywalk"):
                raise SystemExit(f"Unexpected install instruction: {line}")
            packages.append(match[1])
        yield packages, code


def run(cwd, *args, env=None):
    proc = subprocess.run(args, cwd=cwd, env=env, text=True, capture_output=True)
    if proc.returncode:
        raise SystemExit(f"Failed in {cwd.name}: {' '.join(args)}\n{proc.stdout}{proc.stderr}")
    return proc.stdout


def local_tag(directory):
    """Make a throwaway tag of tracked files, including current edits."""
    directory.mkdir()
    for name in run(ROOT, "git", "ls-files", "-z").split("\0"):
        if name and (ROOT / name).is_file():
            target = directory / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, target)
    run(directory, "git", "init", "-q", "-b", "main")
    run(directory, "git", "add", ".")
    run(directory, "git", "-c", "user.name=Example", "-c", "user.email=local@example.org",
        "commit", "--no-gpg-sign", "-qm", "Local package test")
    run(directory, "git", "-c", "tag.gpgSign=false", "tag", TAG)
    return [directory.as_uri(), "--tag", TAG]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--github", action="store_true", help=f"Install the public {REMOTE} tag instead")
    args = parser.parse_args()
    with TemporaryDirectory(prefix="ichor-clients-") as tmp:
        base = Path(tmp).resolve()
        source = [REMOTE] if args.github else local_tag(base / "source")
        env = os.environ.copy()
        if not args.github:
            env["BLOOD_PKG_ALLOW_LOCAL"] = "1"
        for packages, code in examples():
            directory = base / "-".join(packages)
            run(base, "blood", "new", directory.name, "--name", "reader", "--lib", env=env)
            (directory / "example_tests.blood").write_text(code, encoding="utf-8")
            for name in packages:
                caps = ["--caps", "Fs"] if name == "daywalk" else []
                run(directory, "blood", "pkg", "add", *source, "--path", "pkg/" + name,
                    "--name", name, *caps, env=env)
            run(directory, "blood", "pkg", "lock", env=env)
            run(directory, "blood", "check", env=env)
            run(directory, "blood", "test", "--frozen", env=env)
            print("Passed: " + " ".join(packages), flush=True)


if __name__ == "__main__":
    main()
