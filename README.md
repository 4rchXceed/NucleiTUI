# NucleiTUI

A TUI for Nuclei scanner.

## Features
- Realtime output viewing
- Start scans (no pause/resume yet)
- Save output to file

## Installation
1. Clone the repository:
```bash
git clone https://github.com/4rchXceed/NucleiTUI.git
cd NucleiTUI
```
2. Install dependencies:
```bash
pip install -r requirements.txt
```
3. Ensure Nuclei is installed and accessible in your system's PATH.

## Usage
Run the TUI application:
```bash
python main.py
```
Or the WebUI version:
```bash
python webui.py
```

### Views
#### Home
You have:
- Logs view (can also be accessed in nuclei_tui.log)
- Start Nuclei button (to start a new scan)
- Exit
- View running status (if a scan is running)

#### Start Nuclei Scan
- Enter the templates "path" (e.g. http/cves/2025), separated by commas.
- Click on select output file to choose where to save the output.
- Enter the target URL(s), separated by commas.
- Click on Start Scan to begin.

#### Running status
- View realtime output of the running scan.
- Shows (in the header:)
    - Duration
    - Number of requests sent
    - Number of findings
    - Percentage of templates completed
- Listbox with all findings
- RO Input field to find which url is currently being scanned.
- Button to go back.
- TODO: Button to stop the scan.

## Run the webui

`Usage: python webui.py <port> [python-executable]`

## License
MIT, see LICENSE for details.