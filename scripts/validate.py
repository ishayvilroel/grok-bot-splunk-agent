#!/usr/bin/env python3
"""Validate the publishable repository without network access."""

import argparse
import json
import os
import re
import shutil
import subprocess
from collections.abc import Callable
from itertools import takewhile
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit

# These patterns cover private identifiers and handoff residue. Hex escapes keep
# the prohibited words and paths out of the validator source itself.
SCRUB_PATTERNS = {
    "Hebrew character": r"[\u0590-\u05ff]",
    "organization": r"\b\x69cc\b|\x69cc\.co\.il",
    "box path": r"\x2fhome/|\x2fworkspace|agent\x2ddata",
    "email address": r"[\w.!#$%&'*+/=?^_`{|}~-]+@(?:[\w-]+\.)+[a-z]{2,}\b",
    "UUID": r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}",
    "platform name": r"\b\x63ursor\b",
    "personal name": r"\x69shay|\b(?:\x67oni|\x6aessica|\x79ael|\x6eoam|\x67il)\b",
}
CREDIT_NAMES = re.compile(r"\b(?:ishayvilroel|Ishay Vilroel)\b")
MARKER = "BOT_TEMPLATE_" "LINK"
SKILL = Path("skill/splunk-expert/SKILL.md")
ROOT = Path(__file__).resolve().parents[1]
FENCE = re.compile(r"^[ \t]*(?:(?:>\s*)+)?(`{3,}|~{3,})(.*)$")
# Look ahead for inline links so a linked image and its outer link both match.
LINK_START = re.compile(
    r"(?=(?P<inline>(?<!\\)\[(?:\\.|[^\[\]\\]|\[(?:\\.|[^\[\]\\])*\])*\]\(\s*))"
    r"|^ {0,3}\[(?!\^)(?:\\.|[^\]\\\n])+\]:\s*",
    re.MULTILINE,
)
LINK_END = re.compile(r'''\s*(?:(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\([^)]*\))\s*)?\)''')


def files(root: Path, *, publishable: bool = False) -> list[Path]:
    if publishable and (root / ".git").exists():
        # Include files that will be tracked when the dispatcher stages this tree.
        result = subprocess.run(
            ["git", "-c", "core.excludesFile=/dev/null", "ls-files",
             "--cached", "--others", "--exclude-standard", "-z"],
            cwd=root, capture_output=True, check=True,
            env={**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"},
        )
        return sorted({Path(os.fsdecode(name)) for name in result.stdout.split(b"\0") if name})
    paths = []
    for folder, dirs, names in os.walk(root):
        dirs[:] = [name for name in dirs if name != ".git"]
        paths.extend((Path(folder) / name).relative_to(root) for name in names if name != ".git")
    return sorted(paths)


def frontmatter(body: list[str]) -> dict[str, str]:
    fields: dict[str, str] = {}
    for index, line in enumerate(body):
        match = re.fullmatch(r"(name|description)\s*:\s*(.*)", line)
        if not match:
            continue
        key, value = match.groups()
        if key in fields:
            raise ValueError(f"duplicate {key} field")
        quoted = re.fullmatch(r'''('(?:[^']|'')*'|"(?:[^"\\]|\\.)*")\s*(?:#.*)?''', value)
        if quoted:
            fields[key] = quoted[1][1:-1].strip()
            continue
        value = re.split(r"(?:^|\s+)#", value, maxsplit=1)[0].strip()
        if re.fullmatch(r"[>|](?:[+-]?[1-9]?|[1-9][+-]?)", value):
            block = takewhile(lambda line: not line or line[0].isspace(), body[index + 1:])
            value = " ".join(part.strip() for part in block).strip()
        elif value.startswith(("[", "{", "'", '"', ">", "|")):
            raise ValueError(f"{key} must be a text scalar")
        fields[key] = "" if value.lower() in {"null", "~"} else value
    return fields


def skill_frontmatter(root: Path) -> None:
    skills = [path for path in files(root) if path.name == "SKILL.md"]
    if not skills:
        raise ValueError("no SKILL.md files found")
    for path in skills:
        try:
            lines = (root / path).read_text(encoding="utf-8").splitlines()
            if not lines or lines[0] != "---" or "---" not in lines[1:]:
                raise ValueError("expected opening and closing frontmatter delimiters")
            fields = frontmatter(lines[1:lines.index("---", 1)])
            if not fields.get("description") or not fields.get("name"):
                raise ValueError("name and description must be non-empty")
            if fields["name"] != path.parent.name:
                raise ValueError(f"name must match the parent folder ({path.parent.name})")
        except ValueError as error:
            raise ValueError(f"{path}: {error}") from error


def read_object(root: Path, path: str) -> dict[str, object]:
    try:
        data = json.loads((root / path).read_text(encoding="utf-8"))
    except ValueError as error:
        raise ValueError(f"{path}: {error}") from error
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return data


def nonempty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def bot_files(root: Path) -> None:
    for name in ("description.md", "profile.md", "profile.json"):
        if not (root / "bot" / name).is_file():
            raise ValueError(f"bot/{name} is missing")
    profile = read_object(root, "bot/profile.json")
    for key in ("name", "title", "description"):
        if not nonempty(profile.get(key)):
            raise ValueError(f"bot/profile.json needs a non-empty {key}")
    description = (root / "bot/description.md").read_bytes().decode("utf-8")
    if str(profile["description"]).removesuffix("\n") != description.removesuffix("\n"):
        raise ValueError("bot/profile.json description differs from bot/description.md")


def evals_json(root: Path) -> None:
    data = read_object(root, "evals/evals.json")
    if data.get("skill_name") != SKILL.parent.name:
        raise ValueError(f"skill_name must be {SKILL.parent.name}")
    entries = data.get("evals")
    if not isinstance(entries, list) or not entries:
        raise ValueError("evals must be a non-empty list")
    ids: set[int | str] = set()
    for index, entry in enumerate(entries, 1):
        if not isinstance(entry, dict) or not all(
            nonempty(entry.get(key)) for key in ("prompt", "expected_output")
        ):
            raise ValueError(f"eval #{index} needs a non-empty prompt and expected_output")
        identifier = entry.get("id")
        if type(identifier) is not int and not nonempty(identifier):
            raise ValueError(f"eval #{index} needs an integer or non-empty string ID")
        if identifier in ids:
            raise ValueError(f"duplicate eval ID {identifier!r}")
        ids.add(identifier)


def markdown_body(text: str) -> str:
    lines = []
    fence = ""
    for line in text.splitlines():
        match = FENCE.fullmatch(line)
        if fence:
            if match and match[1].startswith(fence) and not match[2].strip():
                fence = ""
            lines.append("")
        elif match and (match[1][0] == "~" or "`" not in match[2]):
            fence = match[1]
            lines.append("")
        else:
            lines.append(line)
    return re.sub(
        r"<!--.*?-->|(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)",
        lambda match: "\n" * match[0].count("\n"), "\n".join(lines), flags=re.DOTALL,
    )


def link_target(text: str, start: int) -> tuple[str, int]:
    angle = re.compile(r"<((?:\\.|[^<>\\\n])*)>").match(text, start)
    if angle:
        return angle[1], angle.end()
    depth = 0
    end = start
    for token in re.finditer(r"\\.|[^\s()\\]+|[()]|\s|\\", text[start:]):
        part = token[0]
        if part.isspace() or (part == ")" and depth == 0):
            break
        depth += (part == "(") - (part == ")")
        end = start + token.end()
    return ("", end) if depth else (text[start:end], end)


def local_links(root: Path) -> None:
    for path in files(root, publishable=True):
        if path.suffix.lower() != ".md":
            continue
        body = markdown_body((root / path).read_text(encoding="utf-8"))
        for match in LINK_START.finditer(body):
            start = match.end("inline") if match["inline"] else match.end()
            target, end = link_target(body, start)
            if not target or (match["inline"] and not LINK_END.match(body, end)):
                continue
            target = re.sub(r"\\([^\w\s])", r"\1", target)
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            destination = unquote(parsed.path)
            folder = root if destination.startswith("/") else root / path.parent
            if not (folder / destination.lstrip("/")).exists():
                line = body.count("\n", 0, match.start()) + 1
                raise ValueError(f"{path}:{line}: missing target {target!r}")


def references_present(root: Path) -> None:
    for path in (Path("README.md"), SKILL):
        text = (root / path).read_text(encoding="utf-8")
        for name in re.findall(r"references/([\w.-]+\.md)\b", text):
            if not (root / SKILL.parent / "references" / name).is_file():
                raise ValueError(f"{path}: missing reference {name}")


def placeholder(root: Path) -> None:
    readme = (root / "README.md").read_text(encoding="utf-8")
    lines = readme.splitlines()
    expected = (f"<!-- {MARKER} -->", "Template link coming soon.")
    if readme.count(MARKER) != 1 or expected not in zip(lines, lines[1:]):
        raise ValueError("README.md needs one template marker followed by its placeholder text")
    for path in files(root, publishable=True):
        if path != Path("README.md") and MARKER.encode() in (root / path).read_bytes():
            raise ValueError(f"{path}: unexpected template marker")


def scrub(root: Path) -> None:
    findings = []
    patterns = {label: re.compile(pattern, re.IGNORECASE) for label, pattern in SCRUB_PATTERNS.items()}
    for path in files(root):
        file = root / path
        text = os.readlink(file) if file.is_symlink() else file.read_bytes().decode("utf-8", errors="replace")
        for number, line in enumerate(text.splitlines(), 1):
            for label, pattern in patterns.items():
                candidate = CREDIT_NAMES.sub(" ", line) if label == "personal name" else line
                matches = pattern.finditer(candidate)
                if label == "email address":
                    matches = (match for match in matches if match[0].split("@", 1)[1].lower()
                               != "users.noreply.github.com")
                if next(matches, None):
                    findings.append(f"{path}:{number} ({label})")
    if findings:
        raise ValueError("; ".join(findings))


CHECKS: dict[str, Callable[[Path], None]] = {
    "skill-frontmatter": skill_frontmatter,
    "bot-files": bot_files,
    "evals-json": evals_json,
    "local-links": local_links,
    "references-present": references_present,
    "placeholder": placeholder,
    "scrub": scrub,
}


def check_failure(check: Callable[[Path], None], root: Path) -> str | None:
    try:
        check(root)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        return str(error).replace(f"{root}{os.sep}", "")
    return None


def validate(root: Path) -> int:
    failed = False
    for name, check in CHECKS.items():
        reason = check_failure(check, root)
        print(f"FAIL {name}: {reason}" if reason else f"PASS {name}")
        failed |= reason is not None
    return int(failed)


def self_test(root: Path) -> int:
    # Each mutation is restored before testing the next, even on failure.
    cases = {
        "skill-frontmatter": (SKILL, "name: splunk-expert", "name: different-skill", "parent folder"),
        "bot-files": ("bot/description.md", "", "\nDifferent instructions.\n", "description differs"),
        "evals-json": ("evals/evals.json", '"id": 2', '"id": 1', "duplicate eval ID"),
        "local-links": ("README.md", "", "\n[broken](missing-artifact.md#section)\n", "missing target"),
        "references-present": (SKILL, "", "\nSee `references/missing-reference.md`.\n", "missing reference"),
        "placeholder": ("bot/profile.md", "", f"\n{MARKER}\n", "unexpected template marker"),
        "scrub": ("bot/profile.md", "", "\nWork folder: /" "work" "space/splunk-bot/.\n", "(box path)"),
    }
    with TemporaryDirectory() as directory:
        copy = Path(directory)
        for relative in files(root, publishable=True):
            (copy / relative).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(root / relative, copy / relative, follow_symlinks=False)
        print("Self-test clean copy")
        if validate(copy):
            return 1
        for name, (relative, old, new, expected) in cases.items():
            path = copy / relative
            original = path.read_bytes()
            changed = original.replace(old.encode(), new.encode(), 1) if old else original + new.encode()
            path.write_bytes(changed)
            reason = check_failure(CHECKS[name], copy)
            path.write_bytes(original)
            if reason is None or expected not in reason:
                print(f"FAIL self-test {name}: expected {expected!r}, got {reason!r}")
                return 1
            print(f"PASS self-test {name}: detected {reason}")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="test each check on a temporary copy")
    args = parser.parse_args()
    raise SystemExit(self_test(ROOT) if args.self_test else validate(ROOT))
