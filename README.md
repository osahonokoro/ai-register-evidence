# Replication package: The unmetered state

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25750106.svg)](https://doi.org/10.5281/zenodo.25750106)

These scripts rebuild the counts, tables, tests and agreement scores in the paper from the original public files.

## 1. Set up (once)

1. Install Python 3.10 or newer from https://www.python.org/downloads/. On Windows, tick "Add Python to PATH".
2. Unzip this package.
3. Open a terminal in the unzipped folder. On Windows, open the folder, type `cmd` in the address bar and press Enter.
4. Type:

       pip install -r requirements.txt

## 2. Run

One at a time, in this order:

    python 1_prepare_data.py
    python 2_footprint_search.py
    python 3_benefit_search.py
    python 4_analysis.py
    python 5_check_paper.py

Or all together:

    python run_all.py

On Windows, if python is not found, type py instead, and py -m pip instead of pip.

On a Mac, type `python3` and `pip3` instead of `python` and `pip`. Results are saved in a new folder called `outputs`. Compare your screen with `expected_output.txt`.

## 3. What each script does

| Script | What it does | Paper | Saves |
| --- | --- | --- | --- |
| 1_prepare_data.py | Reads the four raw files, marks systems in use and adds the final codes | 3.3, Table 1 | records.csv |
| 2_footprint_search.py | Finds passages about energy, carbon, water and computing | 3.4, Table 3, 4.6, 4.7 | footprint_passages.csv |
| 3_benefit_search.py | Finds passages that may give a benefit figure | 3.5 | benefit_passages.csv |
| 4_analysis.py | Counts, confidence intervals, tests and coder agreement | 3.6, Tables 4 and 5, 4.4 to 4.7 | table4.csv, table5.csv, results.csv |
| 5_check_paper.py | Compares step 4 with the numbers in the paper | 3.6 and 4.3 to 4.7 | nothing |
| common.py | Shared tools. Do not run it | | |

## 4. What a script cannot do

People and language models read the passages and chose the codes. The scripts only find passages and count the codes.

- `data/codes/final_codes.csv` lists the 80 records coded as giving a benefit figure.
- "No record states a footprint" is a finding from reading. Use the empty last column of `footprint_passages.csv` to check it yourself.
- Step 3 is a tidied version of several searches used during the study, so its reading list is not identical to the first one. For Canada, every results entry was also read in full.

To test a different decision, edit `final_codes.csv` and run steps 1, 4 and 5 again. Step 5 will show which numbers change.

## 5. Folders

- `data/raw`: the original files.
- `data/codes`: final codes, both AI coders and the human sample.
- `coding`: the coding rules and workbook, the DeepSeek instruction, and the record of the 11 decisions. The Key sheet in the workbook holds the first codes, not the final ones.

## 6. Sources

- United States: github.com/ombegov, 2024 inventory at commit 4a29d13 and 2025 inventory at commit 06c7ebe.
- Canada: Government of Canada AI Register (MVP), April 2026 file, downloaded 22 December 2026 from open.canada.ca. Contains information licensed under the Open Government Licence - Canada.
- United Kingdom: 162 algorithmic transparency records from GOV.UK, collected 22 December 2026. Contains public sector information licensed under the Open Government Licence v3.0.

The coding and these scripts were made with AI assistance (Claude, Anthropic). DeepSeek was the second coder.

## 7. Credits, licence and citation

- Data, codes and scripts: Osahon Okoro, University of Calabar.
- Human coding of the check sample (`data/codes/human_sample.csv`): Obono, Iwara Ofem (coded 39 of the 40 records; R011 was left blank).
- Licence: MIT for the code (`LICENSE`) and CC BY 4.0 for our coding data (`LICENSE-DATA.md`). The government files keep their own terms.
- To cite this package, see `CITATION.cff`.
