# Proofroll · Check numbered photos and JSON files in Google Takeout

**What could get overwritten?** Two ZIPs contain `Photos/IMG_001.jpg` with different contents. Extracting both into one folder could replace a photo. [Check the ZIP paths first](https://proofroll.comet-mink-8698.chatgpt.site/check-zips?utm_source=github&utm_campaign=overwrite). Keep both originals, extract to separate folders and compare the files before deciding what to keep. A matching path alone cannot prove the photos are identical.

## Before you combine ZIP parts

**[Check repeated paths in your browser](https://proofroll.comet-mink-8698.chatgpt.site/check-zips?utm_source=github&utm_campaign=paths)** or download [check-zips.html](check-zips.html) and open it offline. Pick all independent parts from one export at once. No signup, extraction or file upload. This is useful when two export series use the same exact path for different files, as reported in [immich-go #1473](https://github.com/simulot/immich-go/issues/1473).

The screen reads the ZIP central directories and groups exact paths, including JSON. Different recorded sizes or CRCs are reasons to inspect both copies. A matching CRC is insufficient to establish equality. Extract the parts separately and compare actual bytes before removing anything. Renamed files and unrelated folders are outside this check. Limit 500,000 entries total and 128 MiB directory data per ZIP.

### Check letter case before extracting

Try the [two sample ZIP listings](https://proofroll.comet-mink-8698.chatgpt.site/check-zips?utm_source=github&utm_campaign=paths) without choosing any files. Look for two exact repeats and one case warning. You can also run this example in the downloaded HTML.

| ZIP | Recorded path |
|---|---|
| Part 1 | `Photos from 2024/Lake.JPG` |
| Part 2 | `Photos from 2024/lake.jpg` |

On a drive that ignores letter case, extracting both into the same folder can put the second file in the first file's place. Keep the original ZIPs, use a fresh folder for each part and decline overwrite prompts. If the warning says **Inside one ZIP**, separate folders per part are insufficient. Inspect the entries individually before extraction. Preserve each photo with its own metadata.

The new check compares the entire recorded path, treating A through Z like a through z. It includes folder names and JSON sidecars. Different folders such as Album and Archive stay separate. The check does not simulate operating system rules for accented letters, Unicode normalization, trailing spaces or reserved names.

In the local report, `results` contains exact repeats. The separate `caseGroups` list keeps the original spelling, ZIP selection number and entry number. A path may appear in both lists. Never add those counts to estimate lost files. Keep the report private.

### A second export needs its own count

Try the [free filename check](https://proofroll.comet-mink-8698.chatgpt.site/?utm_source=github#check) before extracting. For example, you have parts 001 and 003 of export A and its download list says four. Look for 002 and 004. Re-selecting files with the same numbered prefix keeps your count. Switching to export B with only 001 and 002 clears the old count. Confirm B's own total before deciding whether a part is missing.

- Check one export at a time. If the prefixes are identical across two separate jobs, clear the previous count yourself. Names alone cannot distinguish those jobs.
- Zero-byte parts do not fill a gap in the online filename check. For a long list, save the checklist for the full missing ranges. The downloaded path checker instead stops if it cannot read a ZIP directory.
- The online check reads names and sizes. The offline tool below reads ZIP directories. Keep your original ZIPs. The reports can contain private filenames and should stay on your device.

### Check for missing ZIP numbers in the downloaded tool

Download [check-zips.html](check-zips.html) using GitHub’s **Download raw file** button, then open the saved HTML in a desktop browser. Select the original ZIPs. Enter the total number of ZIPs listed for that export. The count is optional and editable after scanning. This extra check runs in the offline copy.

For example, if you select **takeout-A-001.zip** and **takeout-A-003.zip** and enter **4**, look for **2** and **4** on the download page. Without that total, only the gap at **2** is visible. Confirm the missing names before downloading again. Keep existing files separate.

- Each exact filename prefix has its own sequence starting at 1. A final dash and 3 to 6 digits before .zip are required. A repeated number cannot fill a gap.
- Several prefixes or unrecognized names such as browser copies ending in (1).zip disable the total check. Scanning still checks paths across all selected ZIPs.
- These are filename clues only. An intact sequence does not establish a successful backup. The report includes private archive names, missing ranges, repeated numbers and conflicting paths. Keep it local.

### Reproduce a collision without private photos

In a fresh directory, run `python make_fixture.py`. Select both generated ZIPs together in the checker, then reverse their order. Expect **10 entries, four repeated paths, three with differences** in either order.

| Path fragment | Expected listing |
|---|---|
| IMG_0001.JPG | Same size, different CRCs |
| IMG_0001.JPG.supplemental-metadata.json | Same size, different CRCs |
| SIZE.JPG | Different sizes |
| COPY.JPG | Same size and CRC |
| Album 1 and Album 2 | Independent paths, no collision |

These are test bytes for ZIP listings only. They cannot be imported as photos. The report contains private file paths if run on a real library. Keep it local.

### Test dates with decodable JPEGs

With Pillow installed, run `python series_jpeg.py new-test-folder`. The script creates baseline and swapped pairs of ZIPs in a **new** directory and writes the expected SHA-256 to UTC timestamp mapping. The two 96 × 64 JPEGs have opposite light/dark halves, equal lengths and no EXIF dates. In the baseline, the left-dark image belongs to Jan 1 and the left-light image to Jul 1, 2024 at 12:00 UTC. In the negative control, only the JSON assignments change. The script checks both ZIP orders against the original mapping. It makes no server requests. This tests your comparison method. It does not run an importer or claim to fix its matching.

## Check numbering inside folders

When a folder contains IMG.jpg and IMG(1).jpg, a file named IMG.jpg.supplemental-metadata(1).json can look like an obvious match. An extra JSON record can shift the counters. [A real example from an importer issue](https://github.com/simulot/immich-go/issues/1546) inspired this small read-only checker.

## Run locally

Use Python 3.9 or newer. No packages, API key or network required. Download [frametally-check.py](frametally-check.py) and run it on the independent ZIPs in a single export.

```
python frametally-check.py part-001.zip part-002.zip
```

This only reads the ZIP directory and prints groups with more than one media entry or several sidecars for the same base name. It handles common numbered and -edited names in one relative folder, including members split across different archives. It does not extract or change files. Output contains private paths. Keep it local.

### When two parts have the same filename

If two folders each contain a file called `takeout.zip`, keep both originals in place. To see counts without printing your filenames, run the script in a local terminal with Python 3.9 or newer.

```sh
python frametally-check.py --counts-only "first/takeout.zip" "second/takeout.zip"
```

For a private, detailed view, repeat the command without `--counts-only`. **ZIP 1** means the first distinct input path, and **ZIP 2** means the second. Entry numbers start at 1 in the recorded ZIP directory, including folder entries. Two identical paths in a single ZIP can have different entry numbers. Some archive viewers sort the listing differently. Keep the detailed output local.

To check the result without any photos, put [make_fixture.py](make_fixture.py) and [frametally-check.py](frametally-check.py) in an empty folder, then run these commands.

```sh
python make_fixture.py
python frametally-check.py --counts-only takeout-20261201T120000Z-1-001.zip takeout-20261201T120000Z-2-001.zip
```

Expect **3 groups** containing **6 media entries and 2 JSON entries**. The [browser path check](https://proofroll.comet-mink-8698.chatgpt.site/check-zips?utm_source=github&utm_campaign=paths) counts four repeated paths in these same ZIPs. The difference comes from IMG_0001.JPG and its JSON sidecar. They have two separate paths and belong to one filename group.

Counts cover review groups only. A group can have several possible pairings. A zero count cannot establish that a migration worked. The script reads directory listings only and stops without a report if any ZIP directory is unreadable. The counts option omits names from the report. Your terminal history may still contain the paths you typed. Keep the original files and review privately before making changes.

## A small reproduction

Run `python test_check.py`. The test uses synthetic filenames, including an example with three originals, an edit and four sidecars. A match in the list means “inspect this group”, not that the export is broken. Truncated names, localized suffixes and unsupported media extensions can be missed. Always keep backups.

[Try the interactive example](https://proofroll.comet-mink-8698.chatgpt.site/check-dates?utm_source=github&utm_campaign=numbering) to see how the time evidence changes the candidates.

## Disclosure

We publish [Proofroll Pro for $9](https://proofroll.comet-mink-8698.chatgpt.site/?utm_source=github&utm_campaign=paths#get). [Compare your Takeout files with a local backup for free](https://proofroll.comet-mink-8698.chatgpt.site/checker?utm_source=github&utm_campaign=paths) first. If you only need a list, keep the free report. Pro can copy unmatched originals in batches. The optional Windows edition is sold separately.

The Python and HTML checks here run independently. The original Python filename is retained for compatibility. No affiliation with Google or Immich.
