"""Read-only filename screen for Google Photos Takeout ZIPs. Python 3.9+."""
import argparse
from collections import defaultdict
from pathlib import Path
import re
import zipfile

MEDIA = re.compile(r"\.(?:jpe?g|jfif|png|heic|heif|webp|gif|dng|cr[23]|nef|arw|raw|mp4|mov|avi|mkv|m4v|3gp|tiff?|avif)$", re.I)
SUFFIX = re.compile(r"(?:\.supplemental-metadata)?(?:\(\d+\))?\.json$", re.I)
NUMBER = re.compile(r"(?: *\(\d+\)|-edited)+$", re.I)

def compare(entries):
    groups = defaultdict(list)
    for source, original in entries:
        path = original.replace("\\", "/").casefold()
        base = SUFFIX.sub("", path)
        if not MEDIA.search(base):
            continue
        stem, ext = base.rsplit(".", 1)
        family = NUMBER.sub("", stem) + "." + ext
        groups[family].append(("json" if base != path else "media", source, original))
    for name, rows in sorted(groups.items()):
        n = sum(kind == "media" for kind, _, _ in rows)
        if n and (n > 1 or len(rows)-n > 1):
            yield name, rows

def entries(paths, *, numbered=False):
    for part, path in enumerate(dict.fromkeys(paths), 1):
        with zipfile.ZipFile(path) as z:
            for position, member in enumerate(z.infolist(), 1):
                if not member.is_dir():
                    source = (part, position, path.name) if numbered else path.name
                    yield source, member.filename

def report(paths, counts_only=False):
    # Finish reading all directories before returning any part of a report.
    paths = list(dict.fromkeys(paths))
    groups = list(compare(entries(paths, numbered=True)))
    lines = []
    media = sidecars = 0
    for key, rows in groups:
        if not counts_only:
            lines.append("Group " + ascii(key))
        for kind, (part, index, name), path in rows:
            if kind == "media":
                media += 1
            else:
                sidecars += 1
            if not counts_only:
                lines.append(f"  {kind} ZIP {part} entry {index} {ascii(name)} {ascii(path)}")
    lines.append(f"{len(paths)} ZIP{'s' if len(paths) != 1 else ''} read. "
                 f"{len(groups)} group{'s' if len(groups) != 1 else ''} to review.")
    lines.append(f"Review groups contain {media} media "
                 f"{'entry' if media == 1 else 'entries'} and {sidecars} JSON "
                 f"{'entry' if sidecars == 1 else 'entries'}.")
    lines.append("Names alone cannot prove a pairing. Zero groups does not verify a backup.")
    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--counts-only", action="store_true",
                        help="omit filenames and paths from the report")
    parser.add_argument("zips", nargs="+", type=Path)
    args = parser.parse_args()
    try:
        result = report(args.zips, args.counts_only)
    except (OSError, zipfile.BadZipFile, ValueError, NotImplementedError):
        parser.error("Cannot read every ZIP directory. Check each file separately. No report produced.")
    print(result)

if __name__ == "__main__":
    main()
