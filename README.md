# AI Data Cleaner

![Python](https://img.shields.io/badge/Python-3.x-blue.svg)

Clean messy CSV data — trim, dedupe, fix missing values, normalise case, dates, emails, phones and currency.

## Features

- Trims whitespace and removes duplicate/empty rows
- Normalises names/cities to Title Case, emails to lowercase
- Standardises dates to YYYY-MM-DD from many formats
- Cleans phone numbers and currency values
- Imputes missing numeric values with the column median
- Full cleaning report; demo mode or file-to-file mode
- Pure Python standard library — no installation needed

## How to Run

```bash
python3 ai_data_cleaner.py

# Or clean a real CSV:
python3 ai_data_cleaner.py input.csv output.csv
```

Running it plainly prints a full demo — no input required.

## Author

**Shabd Vyas — AI Engineer**

- Website: https://shabdvyas.in
- LinkedIn: https://www.linkedin.com/in/shabdvyas
- GitHub: https://github.com/shabdvyas
