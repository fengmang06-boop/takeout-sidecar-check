"""Build two tiny ZIP listings for a cross-series check. Only synthetic data."""
import json
from pathlib import Path
import zipfile

def write(root):
    for i, content in enumerate((b"ABCD", b"ABCE"), 1):
        name = f"takeout-20261201T120000Z-{i}-001.zip"
        path = "Takeout/Google Photos/Photos from 2024/IMG_0001.JPG"
        with zipfile.ZipFile(root / name, "x", zipfile.ZIP_DEFLATED) as z:
            z.writestr(path, content)
            z.writestr(path+".supplemental-metadata.json", json.dumps({
                "title": "IMG_0001.JPG",
                "photoTakenTime": {"timestamp":str(1704067200 + i * 3600)}}))
            z.writestr(path.replace("IMG_0001","COPY"), b"same")
            z.writestr(path.replace("IMG_0001","SIZE"), b"A"*i)
            z.writestr(path.replace("Photos from 2024",f"Album {i}"), content)

if __name__ == "__main__":
    write(Path.cwd())
    print("Created two test ZIPs. Placeholder bytes only. Do not import as actual photos.")
