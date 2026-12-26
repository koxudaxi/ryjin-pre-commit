"""Pin every ryjin release on PyPI newer than the one this repository pins: for each, set the
version in pyproject.toml and README.md, commit, and create an annotated tag `v<version>`.
Prereleases are skipped.

usage: python3 scripts/mirror.py          (from the repository root; pushing is left to the caller)
       python3 scripts/mirror.py --check  (verify pyproject.toml, README.md, and hook metadata)
"""

import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PYPROJECT = ROOT / "pyproject.toml"
README = ROOT / "README.md"
HOOKS = ROOT / ".pre-commit-hooks.yaml"

EXPECTED_HOOK_FIELDS = (
    "- id: ryjin",
    "  name: ryjin",
    "  entry: ryjin --affected",
    "  language: python",
    "  types: [python]",
    "  require_serial: true",
)


def version_key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def current() -> str:
    match = re.search(r'"ryjin==([0-9.]+)"', PYPROJECT.read_text(encoding="utf-8"))
    if match is None:
        raise SystemExit("pyproject.toml is missing `ryjin==<version>` dependency")
    return match.group(1)


def releases() -> list[str]:
    with urllib.request.urlopen("https://pypi.org/pypi/ryjin/json", timeout=30) as response:
        data = json.load(response)
    final = [
        v
        for v, files in data["releases"].items()
        if files and re.fullmatch(r"[0-9]+(\.[0-9]+)*", v)
    ]
    return sorted(final, key=version_key)


def tag_exists(tag: str) -> bool:
    res = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", f"refs/tags/{tag}"],
        capture_output=True,
        check=False,
    )
    return res.returncode == 0


def check() -> None:
    version = current()
    pyproject_text = PYPROJECT.read_text(encoding="utf-8")
    ver_match = re.search(r'^version = "([0-9.]+)"', pyproject_text, flags=re.M)
    if ver_match is None or ver_match.group(1) != version:
        raise SystemExit(
            f"pyproject.toml version does not match ryjin=={version}"
        )
    readme_text = README.read_text(encoding="utf-8")
    rev_match = re.search(r"rev: v([0-9.]+)", readme_text)
    if rev_match is None or rev_match.group(1) != version:
        raise SystemExit(f"README.md rev does not match v{version}")
    hooks_text = HOOKS.read_text(encoding="utf-8")
    for line in EXPECTED_HOOK_FIELDS:
        if line not in hooks_text.splitlines():
            raise SystemExit(f".pre-commit-hooks.yaml is missing expected line: {line!r}")
    print(f"hook definition and pins valid for ryjin v{version}")


def pin(version: str) -> None:
    text = PYPROJECT.read_text(encoding="utf-8")
    text = re.sub(r'^version = "[0-9.]+"', f'version = "{version}"', text, flags=re.M)
    text = re.sub(r'"ryjin==[0-9.]+"', f'"ryjin=={version}"', text)
    PYPROJECT.write_text(text, encoding="utf-8")
    readme_text = README.read_text(encoding="utf-8")
    README.write_text(
        re.sub(r"rev: v[0-9.]+", f"rev: v{version}", readme_text),
        encoding="utf-8",
    )
    subprocess.run(["git", "add", str(PYPROJECT), str(README)], check=True)
    subprocess.run(["git", "commit", "-m", f"ryjin {version}"], check=True)
    # An annotated tag: `git push --follow-tags` pushes only annotated tags.
    subprocess.run(["git", "tag", "-a", f"v{version}", "-m", f"ryjin {version}"], check=True)


def main() -> None:
    if sys.argv[1:] == ["--check"]:
        check()
        return
    cur = current()
    available = releases()
    if cur in available and not tag_exists(f"v{cur}"):
        subprocess.run(["git", "tag", "-a", f"v{cur}", "-m", f"ryjin {cur}"], check=True)
        print(f"tagged ryjin {cur}")
    pinned = version_key(cur)
    for version in available:
        if version_key(version) > pinned:
            pin(version)
            print(f"pinned ryjin {version}")


if __name__ == "__main__":
    main()
