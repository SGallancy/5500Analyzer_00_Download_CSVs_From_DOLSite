# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Purpose

Downloads DOL Form 5500 FOIA data (CSV files inside zips) from the DOL EBSA website for a range of filing years. Part of a larger "5500Analyzer" pipeline — this repo handles step 0 (data acquisition).

## Running

```bash
# Defaults to years 2001-2022, default output folder
python download_5500_data_from_DOL_site.py

# Specific year range
python download_5500_data_from_DOL_site.py 2015 2020

# Single year
python download_5500_data_from_DOL_site.py 2022 2022

# Custom output folder
python download_5500_data_from_DOL_site.py 2015 2020 D:\MyData
```

No third-party dependencies — uses only Python stdlib (`urllib`, `zipfile`, `socket`).

## Key Details

- **Output directory**: Defaults to `C:\Users\steve\5500download\<year>\`, overridable via optional 3rd argument
- **Data source**: `https://askebsa.dol.gov/FOIA%20Files/{year}/All/` — tries both `_All.zip` and `_all.zip` capitalization variants
- **Socket timeout**: 60s global default via `socket.setdefaulttimeout()` because `urllib`'s timeout parameter is unreliable on Windows
- **User-Agent spoofing**: Required — DOL server rejects the default Python UA
- **Early exit**: If the first stem (`F_5500`) returns 404 for a year, the entire year is skipped
- **`KNOWN_STEMS` list**: Comprehensive catalog of all known 5500 form schedule file prefixes (2001–2025); not every stem exists for every year
