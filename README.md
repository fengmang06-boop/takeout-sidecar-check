# Check numbered photos and JSON files in Google Takeout

When a folder contains IMG.jpg and IMG(1).jpg, a file named IMG.jpg.supplemental-metadata(1).json can look like an obvious match. An extra JSON record can shift the counters. [A real example from an importer issue](https://github.com/simulot/immich-go/issues/1546) inspired this small read-only checker.

## Run locally

Use Python 3.9 or newer. No packages, API key or network required. Download [frametally-check.py](frametally-check.py) and run it on the independent ZIPs in a single export.

```
python frametally-check.py part-001.zip part-002.zip
```

This only reads the ZIP directory and prints groups with more than one media entry or several sidecars for the same base name. It handles common numbered and -edited names in one relative folder, including members split across different archives. It does not extract or change files. Output contains private paths. Keep it local.

## A small reproduction

Run `python test_check.py`. The test uses synthetic filenames, including an example with three originals, an edit and four sidecars. A match in the list means “inspect this group”, not that the export is broken. Truncated names, localized suffixes and unsupported media extensions can be missed. Always keep backups.

[Try the interactive example](https://frametally.comet-mink-8698.chatgpt.site/check-dates?utm_source=github&utm_campaign=numbering) to see how the time evidence changes the candidates.

## Disclosure

I publish FrameTally, a [separate $9 Windows application](https://frametally.comet-mink-8698.chatgpt.site/?utm_source=github&utm_campaign=numbering). It can save groups with their original JSON files, compare JPEG capture times and verify local copies by content. The script above works independently. Neither project is affiliated with Google or Immich.
