#!/usr/bin/env python3
"""Copy declared common dotenv fields without evaluating or displaying values."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


CORE_KEYS = (
    "IMPRESSUM_NAME", "IMPRESSUM_STRASSE", "IMPRESSUM_PLZ_ORT", "IMPRESSUM_EMAIL",
)
COMMON_KEYS = CORE_KEYS + (
    "IMPRESSUM_FIRMA", "IMPRESSUM_TELEFON", "IMPRESSUM_UST_ID",
    "IMPRESSUM_AMTSGERICHT", "IMPRESSUM_HRB",
)
ASSIGNMENT = re.compile(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=(.*)$")
KEY_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


class EnvError(Exception):
    pass


def entries(text):
    found = {}
    for index, line in enumerate(text.splitlines()):
        match = ASSIGNMENT.match(line)
        if match:
            found.setdefault(match[1], []).append((index, match[2].strip()))
    return found


def one_value(found, key):
    values = found.get(key, [])
    if len(values) > 1:
        raise EnvError(f"Mehrfache Zuweisung für {key}; zuerst eindeutig machen.")
    return values[0][1] if values else None


def empty(raw):
    if raw is None:
        return True
    return bool(re.fullmatch(r"\s*(?:''|\"\")?\s*(?:#.*)?", raw))


def literal(raw, key):
    if raw[:1] in ("'", '"'):
        quote = raw[0]
        escaped = False
        end = None
        for index, char in enumerate(raw[1:], 1):
            if char == quote and not escaped:
                end = index
                break
            escaped = char == "\\" and not escaped if quote == '"' else False
        if end is None or (raw[end + 1:].strip() and not raw[end + 1:].lstrip().startswith("#")):
            raise EnvError(f"{key} benötigt eine vollständige einzeilige dotenv-Zuweisung.")
    if re.search(r"\$\{|\$\(|`", raw):
        raise EnvError(f"{key} benötigt einen literalen Wert ohne Interpolation oder Shell-Ausdrücke.")


def find_source(project, explicit):
    chosen = explicit or os.environ.get("PATIGON_SHARED_ENV_FILE")
    if chosen:
        candidate = Path(chosen).expanduser().resolve()
        if not candidate.is_file():
            raise EnvError("Die angegebene gemeinsame Env-Quelldatei fehlt.")
        return candidate
    secret_dir = os.environ.get("PATIGON_SECRET_DIR")
    if secret_dir:
        directories = [Path(secret_dir).expanduser().resolve()]
    else:
        directories = [parent / name for parent in (project, *list(project.parents)[:3])
                       for name in ("secret", "SECRET")]
    for directory in directories:
        for name in ("env.patigon.shared", "env.patigon"):
            candidate = directory / name
            if candidate.is_file():
                return candidate.resolve()
    raise EnvError("Keine gemeinsame Env-Quelle gefunden; --source oder PATIGON_SECRET_DIR setzen.")


def project_path(project, name):
    path = Path(name).expanduser()
    path = path if path.is_absolute() else project / path
    if path.is_symlink():
        raise EnvError("Env-Ziel bzw. Vorlage darf kein Symlink sein.")
    path = path.resolve()
    if not path.is_relative_to(project):
        raise EnvError("Env-Ziel und Vorlage müssen innerhalb des Projekts liegen.")
    return path


def check_git_target(project, target):
    if not shutil.which("git"):
        return
    def git(*args):
        return subprocess.run(["git", "-C", str(project), *args], capture_output=True)
    if git("rev-parse", "--show-toplevel").returncode != 0:
        return
    relative = str(target.relative_to(project))
    if git("ls-files", "--error-unmatch", "--", relative).returncode == 0:
        raise EnvError("Die Env-Zieldatei ist versioniert; keine gemeinsamen Werte hineinschreiben.")
    if git("check-ignore", "--quiet", "--", relative).returncode != 0:
        raise EnvError("Die Env-Zieldatei muss zuerst in .gitignore ausgeschlossen werden.")


def sync(args):
    project = Path(args.project_dir).expanduser().resolve()
    if not project.is_dir():
        raise EnvError("Das Zielprojekt-Verzeichnis fehlt.")
    template = project_path(project, args.template)
    target = project_path(project, args.target)
    if target == template or "example" in target.name or not target.name.startswith(".env"):
        raise EnvError("Als Ziel eine reale .env-Datei angeben, keine Vorlage.")
    if not template.is_file():
        raise EnvError("Die Env-Vorlage fehlt; zuerst den Schlüsselvertrag anlegen.")
    source = find_source(project, args.source)
    if source == target:
        raise EnvError("Env-Quelle und Ziel müssen verschiedene Dateien sein.")
    check_git_target(project, target)
    template_text = template.read_text(encoding="utf-8-sig")
    declared = entries(template_text)
    includes = args.include or []
    if any(not KEY_NAME.fullmatch(key) for key in includes):
        raise EnvError("--include erwartet einen gültigen Variablennamen.")
    undeclared = sorted(set(includes) - declared.keys())
    if undeclared:
        raise EnvError("Nicht in der Vorlage deklarierte Schlüssel: " + ", ".join(undeclared))
    selected = sorted((set(COMMON_KEYS) | set(includes)) & declared.keys())
    if not selected:
        raise EnvError("Die Vorlage deklariert keine ausgewählten gemeinsamen Schlüssel.")
    source_entries = entries(source.read_text(encoding="utf-8-sig"))
    old_text = target.read_text(encoding="utf-8-sig") if target.exists() else template_text
    target_entries = entries(old_text)
    lines = old_text.splitlines()
    copied, preserved, missing = [], [], []
    for key in selected:
        old_value = one_value(target_entries, key) if target.exists() else None
        if not args.overwrite and not empty(old_value):
            literal(old_value, key)
            preserved.append(key)
            continue
        raw = one_value(source_entries, key)
        if empty(raw):
            if key in CORE_KEYS or key in includes:
                raise EnvError(f"Erforderlicher gemeinsamer Schlüssel fehlt oder ist leer: {key}")
            if not target.exists():
                for index, _ in target_entries.get(key, []):
                    lines[index] = f"{key}="
            missing.append(key)
            continue
        literal(raw, key)
        positions = target_entries.get(key, [])
        if len(positions) > 1:
            raise EnvError(f"Mehrfache Zuweisung im Ziel für {key}; zuerst eindeutig machen.")
        if positions:
            # Refuse partial replacement of an existing multiline assignment.
            if not empty(positions[0][1]):
                literal(positions[0][1], key)
            lines[positions[0][0]] = f"{key}={raw}"
        else:
            lines.append(f"{key}={raw}")
        copied.append(key)
    new_text = "\n".join(lines) + "\n"
    changed = not target.exists() or new_text != old_text
    if not args.dry_run:
        if changed:
            target.parent.mkdir(parents=True, exist_ok=True)
            temporary = None
            try:
                with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=target.parent,
                                                 prefix=".env-sync-", delete=False) as handle:
                    temporary = Path(handle.name)
                    os.fchmod(handle.fileno(), 0o600)
                    handle.write(new_text)
                os.replace(temporary, target)
            finally:
                if temporary is not None and temporary.exists():
                    temporary.unlink()
        else:
            target.chmod(0o600)
    return {"mode": "dry-run" if args.dry_run else "written" if changed else "unchanged",
            "source": str(source), "target": str(target), "copied_keys": copied,
            "preserved_keys": preserved, "missing_optional_keys": missing}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-dir", required=True)
    parser.add_argument("--source")
    parser.add_argument("--template", default=".env.example")
    parser.add_argument("--target", default=".env")
    parser.add_argument("--include", action="append", metavar="KEY")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        print(json.dumps(sync(args), ensure_ascii=False, indent=2))
    except UnicodeError:
        print("Env-Übernahme fehlgeschlagen: Env-Dateien müssen gültiges UTF-8 enthalten.", file=sys.stderr)
        return 1
    except (EnvError, OSError) as error:
        print(f"Env-Übernahme fehlgeschlagen: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
