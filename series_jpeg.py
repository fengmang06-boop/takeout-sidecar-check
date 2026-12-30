"""Generate a two-series input and a negative control. Python 3.9+, Pillow.
Usage: python series_jpeg.py NEW_DIRECTORY
For isolated importer tests only. Do not send these fixtures to a real library.
"""
import datetime as dt
import hashlib
from io import BytesIO
import json
from pathlib import Path
import sys
import zipfile
from PIL import Image

NAME = "IMG_0001.JPG"
MEMBER = "Takeout/Google Photos/Photos from 2024/" + NAME

def image(reverse):
    # Mirrored blocks each on an 8x8 boundary. No EXIF time fallback.
    frame = Image.new("L", (96, 64), 32)
    frame.paste(224, (0,0,48,64) if reverse else (48,0,96,64))
    f = BytesIO()
    frame.save(f, "JPEG", quality=88)
    return f.getvalue()

def pair():
    photos = [image(i) for i in range(2)]
    # A standard JPEG COM segment before EOI equalizes length across encoders.
    length = max(map(len, photos)) + 4
    for i,b in enumerate(photos):
        n = length - len(b) - 4
        assert b[-2:] == b'\xff\xd9'
        photos[i] = b[:-2] + b'\xff\xfe' + (n+2).to_bytes(2,'big') + b'x'*n + b[-2:]
        with Image.open(BytesIO(photos[i])) as im:
            im.load()
            assert (im.getpixel((2, 2)) > 128) == bool(i)
    assert len(photos[0]) == len(photos[1]) and photos[0] != photos[1]
    return photos

def record(t):
    return json.dumps({"title":NAME, "photoTakenTime":{"timestamp":str(t)},
                       "creationTime":{"timestamp":str(t)}}).encode()

def digest(b):
    return hashlib.sha256(b).hexdigest()

def read(paths):
    out = {}
    for path in paths:
        with zipfile.ZipFile(path) as z:
            b = z.read(MEMBER)
            t = json.loads(z.read(MEMBER+".supplemental-metadata.json"))["photoTakenTime"]["timestamp"]
            out[digest(b)] = int(t)
    return out

def make(root):
    photos = pair()
    times = [int(dt.datetime(2024,m,1,12,tzinfo=dt.timezone.utc).timestamp()) for m in (1,7)]
    expected = {digest(p):t for p,t in zip(photos,times)}
    root.mkdir(exist_ok=False)
    for swap in (False,True):
        folder = root / ("swapped" if swap else "baseline")
        folder.mkdir()
        files = []
        for i,b in enumerate(photos):
            path = folder / f"takeout-20241210T120000Z-{i+1}-001.zip"
            with zipfile.ZipFile(path,"x",zipfile.ZIP_DEFLATED) as z:
                z.writestr(MEMBER,b)
                z.writestr(MEMBER+".supplemental-metadata.json",record(times[i ^ int(swap)]))
            files.append(path)
        for order in (files,files[::-1]):
            actual = read(order)
            assert actual.keys() == expected.keys()
            assert (actual == expected) == (not swap)
            print(folder.name, order[0].name, "content set OK, pair matches",sum(actual[k]==t for k,t in expected.items()))
    (root / "expected.json").write_text(json.dumps(expected,indent=2),encoding="utf8")
    print("Bytes per JPEG",len(photos[0]))

if __name__ == '__main__':
    make(Path(sys.argv[1]))
