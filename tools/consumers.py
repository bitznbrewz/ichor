"""Test the documented root install from independent, capability-free clients."""

import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
TAG = "v" + re.search(r'version: "([^"]+)"', (ROOT / "package.blood").read_text(encoding="utf-8"))[1]
REMOTE = f"github:bitznbrewz/ichor@{TAG}"


def examples():
    """Run fenced Blood examples. Only accept the documented install command."""
    for filename in ("README.md", "docs/libraries.md"):
        guide = (ROOT / filename).read_text(encoding="utf-8")
        installs = re.findall(r"^blood pkg add .*$", guide, re.M)
        if installs != [f"blood pkg add {REMOTE}"]:
            raise SystemExit(f"Expected one root install in {filename}, got {installs}")
        blocks = re.findall(r"^```blood\n(.*?)^```$", guide, re.M | re.S)
        if not blocks:
            raise SystemExit(f"No executable examples in {filename}")
        for block in blocks:
            if not block.startswith("namespace reader\n"):
                raise SystemExit(f"Expected a standalone test in {filename}")
            yield block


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
        source = [REMOTE] if args.github else local_tag(base / "ichor")
        env = os.environ.copy()
        if not args.github:
            env["BLOOD_PKG_ALLOW_LOCAL"] = "1"
        blocks = list(examples())
        # "mirror" used to collide with a transitive package of that name.
        for name in ("reader", "mirror"):
            directory = base / name
            run(base, "blood", "new", name, "--lib", env=env)
            package = directory / "package.blood"
            if name == "mirror":
                # Exercise an explicit empty capability set as well as the
                # toolchain's default manifest, which omits this field.
                package.write_text('Package { name: "mirror", version: "0.1.0", caps: [] }\n', encoding="utf-8")
            for index, code in enumerate(blocks):
                test = directory / f"example_{index}_tests.blood"
                test.write_text(code.replace("namespace reader", f"namespace {name}", 1), encoding="utf-8")
            run(directory, "blood", "pkg", "add", *source, env=env)
            run(directory, "blood", "pkg", "lock", env=env)
            manifest = package.read_text(encoding="utf-8")
            if ".Fs" in manifest or manifest.count("Dep {") != 1 or 'name: "ichor"' not in manifest:
                raise SystemExit(f"Expected a single root dependency without capabilities in {name}")
            run(directory, "blood", "check", env=env)
            run(directory, "blood", "test", "--frozen", env=env)
            print(f"Passed {len(blocks)} examples in {name} with ichor {TAG}", flush=True)


if __name__ == "__main__":
    main()
