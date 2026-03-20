# DOL Form 5500 FOIA Data Downloader

Downloads DOL Form 5500 FOIA data files from the [DOL EBSA FOIA site](https://askebsa.dol.gov/FOIA%20Files/) for a given range of filing years. Each year's zip files are downloaded, extracted to CSV, and the zips are deleted automatically.

This is step 0 (data acquisition) of the 5500Analyzer pipeline.

## Requirements

- Python 3.6+
- No third-party dependencies (stdlib only)

## Usage

```
python download_5500_data_from_DOL_site.py [start_year] [end_year] [output_folder]
```

| Arguments | Description |
|-----------|-------------|
| *(none)* | Downloads years 2001-2022 to the default output folder |
| `start_year` | Downloads a single year to the default output folder |
| `start_year end_year` | Downloads the specified year range |
| `start_year end_year output_folder` | Downloads the specified year range to a custom folder |

### Examples

```bash
# Download all default years (2001-2022)
python download_5500_data_from_DOL_site.py

# Download a single year
python download_5500_data_from_DOL_site.py 2024

# Download a range of years
python download_5500_data_from_DOL_site.py 2020 2024

# Download to a custom output folder
python download_5500_data_from_DOL_site.py 2020 2024 D:\MyData
```

## Output Structure

Files are extracted into year-specific subfolders:

```
<output_folder>/
  2020/
    F_5500_2020_All.csv
    F_5500_SF_2020_All.csv
    F_SCH_A_2020_All.csv
    ...
  2021/
    ...
```

## What Gets Downloaded

The script downloads 42 known file stems covering Form 5500 and its schedules (A, C, D, DCG, G, H, I, MB, MEP, R, SB). Not all stems exist for every year — missing files are skipped automatically. If the primary file (`F_5500`) is not found for a year, the entire year is skipped.

## Data Source

All data is sourced from the DOL Employee Benefits Security Administration (EBSA) FOIA dataset at `https://askebsa.dol.gov/FOIA%20Files/{year}/All/`.
