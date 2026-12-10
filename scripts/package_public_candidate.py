#!/usr/bin/env python3
"""Build an isolated, reproducible review candidate; release validation fails closed."""
import argparse
import json
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "public-candidate"
FILES = ("plugin.json", "skills/vantrecomb-ai-procurement/SKILL.md")
PREFIX = "vantrecomb-procurement-plugin/"


def collect(source=SOURCE):
    result = {}
    for name in FILES:
        path = source / name
        # Every component must be an ordinary file/directory under our source.
        for component in (path, *path.parents):
            if component == source.parent:
                break
            if component.is_symlink():
                raise ValueError(f"symlink rejected: {name}")
        if not path.is_file():
            raise ValueError(f"missing input: {name}")
        result[name] = path.read_bytes()
    return result


def validate(files):
    errors = []
    if set(files) != set(FILES):
        errors.append("unexpected or missing candidate files")
    for name, data in files.items():
        parts = name.lower().split("/")
        if ("apps" in parts or ".app.json" in parts or ".." in parts
                or name.startswith("/") or any(p.startswith(".env") for p in parts)):
            errors.append(f"forbidden path: {name}")
        if re.search(rb'asdk_app_[A-Za-z0-9]+|-----BEGIN [A-Z ]*PRIVATE KEY-----|sk-proj-[A-Za-z0-9_-]+', data):
            errors.append(f"private binding or credential marker: {name}")
    try:
        manifest = json.loads(files["plugin.json"])
        if not manifest.get("version"):
            errors.append("release version is undecided")
        # No contract is implemented yet: adding an arbitrary field must not pass.
        errors.append("verified MCP declaration and authentication contract are missing")
        if "apps" in manifest or "apps" in manifest.get("extensions", {}).get("com.openai", {}):
            errors.append("private app binding is forbidden")
    except (KeyError, ValueError, TypeError):
        errors.append("invalid manifest")
    return errors


def build(output, source=SOURCE):
    output = output.resolve()
    if output.is_relative_to(ROOT.resolve()):
        raise ValueError("write archive outside the repository")
    files = collect(source)
    # Reject any unexpected contents before writing, while allowing the intentionally
    # unresolved release gates to remain visible in the review-only archive.
    errors = validate(files)
    blockers = {"release version is undecided", "verified MCP declaration and authentication contract are missing"}
    if set(errors) - blockers:
        raise ValueError("; ".join(errors))
    with zipfile.ZipFile(output, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(PREFIX + name, (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="new review-only ZIP outside the repository")
    parser.add_argument("--validate", action="store_true", help="check release readiness (fails while unknown)")
    args = parser.parse_args()
    if not args.output and not args.validate:
        parser.error("choose --output and/or --validate")
    try:
        errors = build(args.output) if args.output else validate(collect())
        if args.output:
            print(f"Review-only archive: {args.output}")
        for error in errors:
            print(f"BLOCKED: {error}")
        return 1 if args.validate and errors else 0
    except (ValueError, OSError) as error:
        parser.exit(2, f"error: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
