"""Getting newly released sessions. In the terminal:

    python -m bootcamp update

It downloads the current course and adds what you do not have yet. A file that you have changed, such as a
notebook you have run, is never replaced. When the course moves or drops a file, your copy of the old one is
removed only if you never changed it.
"""
from __future__ import annotations

import hashlib
import io
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path
from urllib.request import urlopen

REPO = Path(__file__).resolve().parent.parent
RELEASE = Path(__file__).with_name("release.json")
HELPER = "bootcamp/"                                       # always replaced: a fix to the helper must reach everyone
BUILT_ONCE = ".devcontainer/"                              # a Codespace is built from this once; changing it later only nags
YOURS = (".env", ".cache/", ".venv/", ".git/", "outputs/")   # never touched


def fingerprint(data: bytes) -> str:
    """The same for a file whether its lines end the Windows way or the other way."""
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def release() -> dict | None:
    """What this copy of the course was released from, or None for a copy that was not released."""
    return json.loads(RELEASE.read_text(encoding="utf-8")) if RELEASE.is_file() else None


def address(info: dict) -> str:
    return f"https://github.com/{info['repo']}/archive/refs/heads/{info.get('branch', 'main')}.zip"


def _numbers(paths: list[str], pattern: str) -> list[int]:
    return sorted({int(found.group(1)) for path in paths if (found := re.match(pattern, path))})


def _span(numbers: list[int]) -> str:
    if len(numbers) > 2 and numbers == list(range(numbers[0], numbers[-1] + 1)):
        return f"{numbers[0]} to {numbers[-1]}"
    return ", ".join(str(number) for number in numbers[:-1]) + (" and " if len(numbers) > 1 else "") + str(numbers[-1])


def update(source: str | None = None, folder: Path = REPO, say=print, install=True) -> dict:
    """Bring this folder up to date. Returns the paths that were added, replaced and kept."""
    info = release()
    if not info:
        say("This copy of the course was not made from a release, so there is nothing to update it from.")
        return {}
    released = info.get("files", {})                 # every file as it was when this copy was released
    say("Downloading the current course...")
    try:
        with urlopen(source or address(info), timeout=120) as reply:
            archive = zipfile.ZipFile(io.BytesIO(reply.read()))
    except Exception as problem:
        say(f"The download did not work: {problem}\nCheck your internet connection and run this again.")
        return {}
    names = [name for name in archive.namelist() if not name.endswith("/")]
    top = names[0].split("/", 1)[0] + "/"
    added, replaced, kept = [], [], []
    for name in names:
        path = name[len(top):]
        if not path or path.startswith(YOURS) or path.endswith("/.env") or "__pycache__/" in path:
            continue
        data, target = archive.read(name), Path(folder) / path
        if target.exists():
            mine, new = fingerprint(target.read_bytes()), fingerprint(data)
            if mine == new or path.startswith(BUILT_ONCE):
                continue
            if not path.startswith(HELPER):
                if new == released.get(path):
                    continue                         # nothing new to get: the difference is your own work
                if mine != released.get(path):
                    kept.append(path)                # there is a newer version, but you changed yours, so yours stays
                    continue
            replaced.append(path)
        else:
            added.append(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)

    # Files the course has moved or dropped since an earlier release. Yours go only if they are exactly as released.
    removed, left = [], []
    record = top + "bootcamp/release.json"
    retired = json.loads(archive.read(record)).get("retired", {}) if record in archive.namelist() else {}
    for path, was in retired.items():
        target = Path(folder) / path
        if path.startswith(YOURS) or not target.is_file():
            continue
        if fingerprint(target.read_bytes()) != was:
            left.append(path)                        # you changed it, so it stays where it is
            continue
        target.unlink()
        removed.append(path)
        parent = target.parent
        while parent != Path(folder) and not any(parent.iterdir()):      # a folder left empty goes too
            parent.rmdir()
            parent = parent.parent

    sessions = _numbers(added, r"sessions/(\d+)/")
    projects = _numbers(added, r"projects/project-(\d+)-[^/]*-learner-version/")
    finished = _numbers(added, r"projects/project-(\d+)-[^/]*-instructor-version/")
    if sessions:
        say(f"New: Session{'s' if len(sessions) > 1 else ''} {_span(sessions)}")
    if projects:
        say(f"New: Project{'s' if len(projects) > 1 else ''} {_span(projects)}")
    if finished:
        say(f"New: the instructor's finished version of Project{'s' if len(finished) > 1 else ''} {_span(finished)}")
    if added or replaced:
        say(f"{len(added)} file{'' if len(added) == 1 else 's'} added, {len(replaced)} brought up to date.")
    elif not removed:
        say("You already have everything that has been released.")
    if removed:
        say(f"{len(removed)} file{'' if len(removed) == 1 else 's'} from an earlier layout of the course "
            f"{'was' if len(removed) == 1 else 'were'} removed. You had not changed {'it' if len(removed) == 1 else 'any of them'}.")
    if left:
        say(f"The course has moved or dropped {len(left)} file{'' if len(left) == 1 else 's'} that you have changed, so "
            f"{'it is' if len(left) == 1 else 'they are'} still where you left {'it' if len(left) == 1 else 'them'}: "
            + ", ".join(left[:4]) + (" and others" if len(left) > 4 else "") + ".")
    if kept:
        one = len(kept) == 1
        say(f"{len(kept)} file{' has' if one else 's have'} a newer version, but you have changed "
            f"{'yours, so it was' if one else 'yours, so they were'} left as {'it is' if one else 'they are'}: "
            + ", ".join(kept[:4]) + (" and others" if len(kept) > 4 else "")
            + ". To get the newer version of one, rename yours and run the update again.")
    if install and "requirements.txt" in added + replaced:
        say("The list of packages changed. Installing...")
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--disable-pip-version-check",
                        "-r", str(Path(folder) / "requirements.txt")], check=False)
    return {"added": added, "replaced": replaced, "kept": kept, "removed": removed, "left": left}
