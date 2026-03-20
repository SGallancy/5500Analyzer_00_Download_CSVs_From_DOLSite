"""
Generalized DOL Form 5500 FOIA data downloader.

Downloads all zip files containing "_All" from the DOL EBSA FOIA site
for a given range of years. Extracts contents to year-specific subfolders
and deletes the zip files.

Usage:
    python download_all_years.py                          # defaults to 2001-2022, default output folder
    python download_all_years.py 2015 2020                # specific range
    python download_all_years.py 2022 2022                # single year
    python download_all_years.py 2015 2020 D:\\MyData      # custom output folder
"""

import os
import socket
import sys
import urllib.error
import urllib.request
import zipfile

# Hard socket timeout -- ensures all network calls fail fast on unresponsive
# servers.  urllib's timeout= parameter is unreliable on Windows.
socket.setdefaulttimeout(60)

BASE_URL = "https://askebsa.dol.gov/FOIA%20Files/{year}/All/"
DEFAULT_BASE_DIR = r"C:\Users\steve\5500download"

# Comprehensive list of known file stems across all years (2001-2025).
# Not all stems exist for every year -- the script will skip missing ones.
KNOWN_STEMS = [
    "F_5500",
    "F_5500_SF",
    "F_5500_SF_PART7",
    "F_SCH_A",
    "F_SCH_A_PART1",
    "F_SCH_C",
    "F_SCH_C_PART1_ITEM1",
    "F_SCH_C_PART1_ITEM2",
    "F_SCH_C_PART1_ITEM2_CODES",
    "F_SCH_C_PART1_ITEM3",
    "F_SCH_C_PART1_ITEM3_CODES",
    "F_SCH_C_PART2",
    "F_SCH_C_PART2_CODES",
    "F_SCH_C_PART3",
    "F_SCH_D",
    "F_SCH_D_PART1",
    "F_SCH_D_PART2",
    "F_SCH_DCG",
    "F_SCH_DCG_PLAN_TRANSFER",
    "F_SCH_G",
    "F_SCH_G_PART1",
    "F_SCH_G_PART2",
    "F_SCH_G_PART3",
    "F_SCH_H",
    "F_SCH_H_PART1",
    "F_SCH_I",
    "F_SCH_I_PART1",
    "F_SCH_MB",
    "F_SCH_MB_PART1",
    "F_SCH_MB_PART2",
    "F_SCH_MB_ACTV_PART_DATA",
    "F_SCH_MB_EMP_CONT_WITH_LIAB",
    "F_SCH_MB_PROJ_EXP_BENEF_PAY",
    "F_SCH_MB_WITHD_LIAB_AMT",
    "F_SCH_MEP",
    "F_SCH_MEP_PART2",
    "F_SCH_R",
    "F_SCH_R_PART1",
    "F_SCH_SB",
    "F_SCH_SB_PART1",
    "F_SCH_SB_ACTV_PART_DATA",
    "F_SCH_SB_EXPECT_BEN_PAYMTS",
]

# Browser-like User-Agent -- DOL server may reject the default Python UA.
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")


def log(msg, **kwargs):
    """Print and immediately flush so output appears in real time."""
    print(msg, **kwargs)
    sys.stdout.flush()


def _urlopen(url):
    """Open *url* with a browser UA and return the response object."""
    req = urllib.request.Request(url)
    req.add_header("User-Agent", UA)
    return urllib.request.urlopen(req)


def _download_file(url, dest_path):
    """Download *url* to *dest_path* in streaming chunks. Returns bytes written."""
    total = 0
    with _urlopen(url) as resp, open(dest_path, "wb") as out:
        while True:
            chunk = resp.read(1024 * 1024)
            if not chunk:
                break
            out.write(chunk)
            total += len(chunk)
    return total


def download_year(year, base_dir):
    """Download, extract, and clean up all FOIA zip files for one year."""
    year_dir = os.path.join(base_dir, str(year))
    os.makedirs(year_dir, exist_ok=True)

    log(f"\n{'='*60}")
    log(f"  Year {year}")
    log(f"{'='*60}")

    # Build (primary_url, fallback_url) pairs per stem -- try "All" then "all".
    base = BASE_URL.format(year=year)
    stems_urls = []
    for stem in KNOWN_STEMS:
        stems_urls.append((
            base + f"{stem}_{year}_All.zip",
            base + f"{stem}_{year}_all.zip",
        ))

    downloaded = 0
    skipped = 0
    total_extracted = 0
    year_has_any = False  # track if this year has any files at all

    for i, url_candidates in enumerate(stems_urls, 1):
        zip_name = url_candidates[0].split("/")[-1]
        zip_path = os.path.join(year_dir, zip_name)
        log(f"  [{i:2d}/{len(stems_urls)}] {zip_name}...", end=" ")

        success = False
        for url in url_candidates:
            try:
                _download_file(url, zip_path)
                success = True
                break
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    continue  # try next capitalization
                log(f"HTTP {e.code}", end=" ")
                break
            except (urllib.error.URLError, OSError) as e:
                log(f"ERR({e})", end=" ")
                break

        if not success:
            if os.path.exists(zip_path):
                try:
                    os.remove(zip_path)
                except OSError:
                    pass
            skipped += 1
            log("not available")
            # If the very first stem (F_5500) is 404, the whole year likely
            # doesn't exist -- bail out early to save time.
            if i == 1 and not year_has_any:
                log(f"  F_5500 not found -- skipping rest of year {year}.")
                break
            continue

        year_has_any = True

        # Extract and clean up
        try:
            with zipfile.ZipFile(zip_path, "r") as zf:
                names = zf.namelist()
                zf.extractall(year_dir)
            os.remove(zip_path)
            downloaded += 1
            total_extracted += len(names)
            log(f"OK ({len(names)} files)")
        except Exception as e:
            log(f"EXTRACT ERROR: {e}")
            if os.path.exists(zip_path):
                try:
                    os.remove(zip_path)
                except OSError:
                    pass

    # Summary
    extracted_size = 0
    for entry in os.scandir(year_dir):
        if entry.is_file():
            extracted_size += entry.stat().st_size
    size_mb = extracted_size / (1024 * 1024)
    total_tried = len(stems_urls) - skipped
    log(f"\n  {year} summary: {downloaded}/{total_tried} zips downloaded, "
        f"{total_extracted} files extracted, {size_mb:.1f} MB total")


def main():
    start_year = 2001
    end_year = 2022
    base_dir = DEFAULT_BASE_DIR

    if len(sys.argv) >= 4:
        start_year = int(sys.argv[1])
        end_year = int(sys.argv[2])
        base_dir = sys.argv[3]
    elif len(sys.argv) >= 3:
        start_year = int(sys.argv[1])
        end_year = int(sys.argv[2])
    elif len(sys.argv) == 2:
        start_year = int(sys.argv[1])
        end_year = start_year

    log(f"DOL Form 5500 FOIA Downloader")
    log(f"Years: {start_year} - {end_year}")
    log(f"Output: {base_dir}\\<year>\\")

    for year in range(start_year, end_year + 1):
        download_year(year, base_dir)

    log(f"\nAll done!")


if __name__ == "__main__":
    main()
