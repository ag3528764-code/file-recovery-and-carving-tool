# File recovery tool: Phase 2 documentation

# link : https://filerecoverytool.streamlit.app/demo_recover

## 1. Overview

This project recovers deleted files using signature-based file carving. It reads a drive or disk image byte by byte, finds known file headers and saves the files it can rebuild. It doesn’t depend on the file system’s records.

Phase 1 was familiar with 11 file types only . In Phase 2 adds many more file types, more accurate recovery, Windows drive support and a web interface.

## 2. Changes in Phase 2

| Area | Phase 1 | Phase 2 |
| --- | --- | --- |
| File types | 11 | 814 (803 loaded from CSV file) |
| Signature search | One signature at a time | All signatures in one pass (Aho-Corasick) |
| Block boundaries | Signatures could be missed | Blocks overlap, so they are found |
| End of PNG, AVI, ZIP, DOCX, XLSX, PPTX | Guessed | Read from the file’s own structure |
| Windows drives | Not reliable | Read in whole sectors |
| Time limit | Linux only | Linux and Windows |
| Interface | Command line | Streamlit web app |
| New file types | Edit the code | Request form with email |
| Evaluation | None | Dashboard metrics, graphs and report |

- The **Aho–Corasick algorithm** is **a string-searching algorithm that finds all occurrences of a fixed set of keywords in a text in a single pass**

## 3. Project files

| File | Purpose |
| --- | --- |
| `app.py` | Web interface |
| `recovery_tool.py` | Scanning and recovery engine |
| `signature_loader.py` | Loads the CSV and searches for signatures |
| `signatures.csv` | Signature database |
| `evaluate.py` | Compares recovered files with originals |
| `.streamlit/secrets.toml` | Email settings (private, never shared) |
| `requirements.txt` | Library list for hosting |

The app also creates `requests.csv` (file type requests), `last_run.txt` (latest result folder) and a log in each result folder.

## 4. How it works

1. The user chooses a drive or image, an output folder and file types.
2. The app starts the recovery engine as a separate process and shows its progress.
3. The engine reads the source block by block, without writing to it.
4. The matcher finds headers, and the engine checks every part of the signature.
5. The engine finds where the file ends, validates it and saves it in a folder for its type.
6. The Dashboard shows the results of the latest run.

## 5. Code description

### Recovery engine (recovery\_tool.py)

| Part | What it does |
| --- | --- |
| `FILE_SIGNATURES`, `FILE_TRAILERS`, `MAX_FILE_SIZES` | Headers, end markers and size limits |
| `png_length`, `zip_length`, `avi_length` | Find the real end of a file |
| `WindowsVolume` | Sector-aligned reading of Windows drives |
| `scan_device` | Opens the source and starts the scan |
| `_scan_device_data` | Reads blocks and finds signatures |
| `_recover_file` | Extracts, validates and saves one file |
| `_read_by_structure` | Reads until the file structure says it ends |
| `_read_until_trailer`, `_read_file_heuristic` | Methods for the other file types |
| `_print_summary` | Writes totals to the log |

### Signature loader (signature\_loader.py)

- `load_csv` reads header and end patterns. It skips weak, very short, regex, unnamed and already built-in entries.
- `build_matcher` builds one search structure for all chosen signatures.
- `find_matches` returns each match and its position.

### Web app (app.py)

- **Dashboard:** number of files, size, data scanned, time, graphs, file table, success percentages and report download.
- **Recover files:** source, output, file types, block size, scan and time limits, deep scan.
- **Request file type:** checks the header against sample files, saves the request and emails it to anuraggoyal001156@gmail.com.

Drive tools appear only when the app runs on the local computer. A hosted copy shows only the request page.

## 6. Technologies

Python, Streamlit (web interface), pandas (tables), pyahocorasick (multi-signature search) and smtplib (email, using a Gmail app password).

## 7. How to run

1. Install the libraries: `python -m pip install streamlit pandas pyahocorasick`
2. Open the project folder in a terminal. Use an Administrator terminal for a real Windows drive.
3. Start the app: `python app.py`
4. Under Recover files, enter a drive such as `G:` or the path of a disk image.
5. Save results to a different drive, then open the Dashboard.

## 8. Evaluation method

Copy known files to a test drive, delete them, run the recovery, then upload the originals on the Dashboard.

- **Exact recovery %** = identical files ÷ original files × 100
- **Complete content %** = (identical files + files with extra bytes) ÷ original files × 100

| Test | Files deleted | Exact | Complete content | Time |
| --- | --- | --- | --- | --- |
| Normal delete | \[ \] | \[ \] | \[ \] | \[ \] |
| Quick format | \[ \] | \[ \] | \[ \] | \[ \] |
| Large drive | \[ \] | \[ \] | \[ \] | \[ \] |

## 9. Limitations

- Most new file types have no end rule, so files can carry extra data up to 10 MB. They haven’t been tested one by one.
- JPG, PDF and GIF files can be cut short.
- Fragmented files usually can’t be rebuilt.
- Data erased by SSD TRIM or overwritten can’t be recovered.
- Original file names and folders aren’t restored.
- ZIP-based types can produce duplicate results.
- New file type requests are added by hand.

## 10. CHALLENGE FOR NEXT FINAL PHASE

- Better end detection for JPG, PDF, GIF and MP4.
- Removal of duplicate results.
- An admin page to approve requests.
- Testing with more drives and file systems.
- Encryption features were considered and left out of the final version.

## 11. HOW TO RUN THIS CODE

- run on terminal “python app.py” or “python -m streamlit run app.py”

12. ## Email setup and troubleshooting

Requests from the app are sent through Gmail. Gmail accepts only an app password here, not the normal account password.

### Step 1: Create a Gmail app password

1. Sign in at myaccount.google.com/security.
2. Turn on 2-Step Verification.
3. Open myaccount.google.com/apppasswords.
4. Enter a name, such as `recovery tool`, and click Create.
5. Copy the 16 letters that Google shows.

### Step 2: Save the settings

In the folder that contains `app.py`, run these commands in PowerShell:

```
mkdir .streamlit -Force
notepad .streamlit\secrets.toml
```

Put these two lines in the file, then save it:

```
EMAIL_ADDRESS = "anuraggoyal001156@gmail.com"
EMAIL_APP_PASSWORD = "your 16-letter app password"
```

### Step 3: Restart and test

1. Press Ctrl + C to stop the app.
2. Start it again with `python app.py`.
3. Open Request file type.
4. Enter extension `anutest`, header `54 45 53 54` and position `0`.
5. Create a sample file with the command below, upload it and click Send request.
6. Check the inbox and spam folder.

```
Set-Content -Path sample.anutest -Value "TEST sample file" -Encoding ascii
```

If `anutest` has since been added as a supported type, use another extension.

### Step 4: Fix errors

The app shows the reason under the red message.

| Message or sign | Cause | Fix |
| --- | --- | --- |
| Missing EMAIL\_ADDRESS or EMAIL\_APP\_PASSWORD | Settings file not read | Check the folder and file name (not `secrets.toml.txt`), and use straight quotes |
| SMTPAuthenticationError | Password rejected | Create a new app password for the same account |
| SMTPServerDisconnected at login | Seen when a normal 8-character password was used | Use the 16-letter app password |
| TimeoutError or connection error | Network, VPN or antivirus blocking | Try a mobile hotspot and turn off the VPN |

To check that Gmail can be reached, run:

```
Test-NetConnection smtp.gmail.com -Port 587
```

`TcpTestSucceeded : True` means the network connection works.

### Security rules

- Never share the app password or show it in a screenshot.
- Never upload `secrets.toml` to GitHub.
- On Streamlit Community Cloud, enter the two settings in the app’s Secrets box.
- If a password is exposed, delete or change it at once.
