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

def entries(paths):
    for path in dict.fromkeys(paths):
        with zipfile.ZipFile(path) as z:
            for member in z.infolist():
                if not member.is_dir():
                    yield path.name, member.filename

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zips", nargs="+", type=Path)
    args = parser.parse_args()
    try:
        groups = list(compare(entries(args.zips)))
    except (OSError, zipfile.BadZipFile, ValueError) as exc:
        parser.error(ascii(str(exc)))
    for key, rows in groups:
        print("\nGroup", ascii(key))
        for kind, part, path in rows:
            print(" ", kind, ascii(part), ascii(path))
    print(f"\n{len(groups)} groups to review. Names alone cannot prove a pairing.")

if __name__ == "__main__":
    main()
