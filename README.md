# Excel-to-Browser Automation (V6 Enterprise)

A production-grade, high-performance Python CLI tool designed for large-scale data entry automation. It reads structured records from Excel files and automates web portal interactions using Playwright.

## 🚀 Key Features

- **V6 Enterprise Engine**: Parallel processing using `ThreadPoolExecutor` for massive speed gains.
- **Profile-Based Architecture**: Store site-specific selectors, URLs, and field mappings in dynamic JSON profiles (see `configs/`).
- **Robust Error Handling**: Automatic screenshots on failure, multi-attempt retry logic, and session recovery.
- **Smart Header Mapping**: Auto-detects Excel headers using normalized keys and configurable aliases.
- **Dry Run Mode**: Test your automation logic safely without submitting any forms.
- **Headless/Headed Support**: Run in the background for production or with a visible browser for debugging.
- **Detailed Logging**: Comprehensive log streaming and failure export to Excel for easy troubleshooting.

---

## 🛠️ Prerequisites

| Requirement | Details |
|---|---|
| **Python** | 3.10+ (utilizes modern features like `match/case`) |
| **OS** | Windows, macOS, Linux |
| **Browser** | Chromium (managed via Playwright) |

---

## ⚙️ Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/AkashDavidKumar/excel_automation-.git
   cd excel_automation-
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Playwright Browsers**:
   ```bash
   playwright install chromium
   ```

---

## 🏃 Usage

### CLI Execution
Run the main automation engine with a specific Excel file and configuration profile:

```bash
python automation.py --file your_data.xlsx --profile configs/registration_site.json
```

### Web Dashboard (Optional)
For a visual monitoring experience:
```bash
python web_ui/app.py
```
Then navigate to `http://127.0.0.1:5000` in your browser.

---

## 📂 Configuration (`config.py` & JSON Profiles)

### Global Settings (`config.py`)
| Variable | Description |
|---|---|
| `MAX_WORKERS` | Number of parallel threads (Default: 3) |
| `TIMEOUT_MS` | Global timeout for browser actions (10s) |
| `HEADLESS` | Whether to hide the browser window |
| `DRY_RUN` | If `True`, logic runs but no forms are submitted |

### Site Profiles (`configs/*.json`)
Profiles allow you to switch between different websites without changing the core code. Each profile contains:
- `url` & `login_url`
- `selectors`: For login, search, and navigation.
- `field_mapping`: Maps Excel data keys to CSS selectors.

---

## ❌ Troubleshooting

- **`ModuleNotFoundError`**: Ensure you've run `pip install -r requirements.txt`.
- **`TimeoutError`**: Often caused by slow network or incorrect CSS selectors. Verify selectors in your JSON profile or `config.py`.
- **`data.xlsx` not found**: Place your data file in the root directory or use the `--file` argument.

---

## 📜 License
Internal Use Only.
