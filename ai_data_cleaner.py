#!/usr/bin/env python3
"""AI Data Cleaner - clean messy CSV-style data with the stdlib only.

Run plainly for a demo on messy sample data, or:
    python3 ai_data_cleaner.py input.csv output.csv
"""
import csv
import io
import re
import sys
from collections import Counter
from datetime import datetime

MISSING = {"", "na", "n/a", "null", "none", "-", "?", "unknown"}
DATE_FORMATS = ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y",
                "%d %b %Y", "%d %B %Y", "%Y/%m/%d")


def normalise_date(value):
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(value.strip(), fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return value


def clean_value(value, header=""):
    if value is None:
        return ""
    v = re.sub(r"\s+", " ", str(value)).strip()
    if v.lower() in MISSING:
        return ""
    h = header.lower()
    if "date" in h or "dob" in h or "joined" in h:
        return normalise_date(v)
    if "email" in h:
        return v.lower()
    if "phone" in h or "mobile" in h:
        digits = re.sub(r"\D", "", v)
        return digits[-10:] if len(digits) >= 10 else digits
    if any(k in h for k in ("name", "city", "state", "country")):
        return v.title()
    # Strip currency/commas from numeric-looking values
    if re.fullmatch(r"[₹$]?\s*[\d,]+(?:\.\d+)?", v):
        return v.replace("₹", "").replace("$", "").replace(",", "").strip()
    return v


def clean_rows(rows):
    """rows: list of dicts. Returns (cleaned_rows, report dict)."""
    if not rows:
        return [], {"input_rows": 0, "output_rows": 0}
    headers = list(rows[0].keys())
    cleaned, seen = [], set()
    stats = Counter()
    for row in rows:
        new = {h: clean_value(row.get(h, ""), h) for h in headers}
        stats["cells_fixed"] += sum(
            1 for h in headers if str(row.get(h, "")) != new[h])
        stats["missing_filled_blank"] += sum(1 for h in headers if new[h] == "")
        key = tuple(new[h].lower() for h in headers)
        if key in seen:
            stats["duplicates_removed"] += 1
            continue
        if all(v == "" for v in new.values()):
            stats["empty_rows_removed"] += 1
            continue
        seen.add(key)
        cleaned.append(new)
    # Fill missing numeric cells with the column median (simple imputation)
    for h in headers:
        nums = sorted(float(r[h]) for r in cleaned
                      if re.fullmatch(r"-?\d+(?:\.\d+)?", r[h] or ""))
        if nums and len(nums) >= max(2, len(cleaned) // 2):
            median = nums[len(nums) // 2]
            for r in cleaned:
                if r[h] == "":
                    r[h] = str(int(median)) if median == int(median) else str(median)
                    stats["missing_imputed_median"] += 1
    report = {"input_rows": len(rows), "output_rows": len(cleaned), **stats}
    return cleaned, report


def rows_to_csv(rows):
    if not rows:
        return ""
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


SAMPLE = """name,email,phone,city,joined_date,salary
  shabd vyas , SHABD@Example.COM ,+91 99506 07983, sagwara ,05/12/2026,"₹45,000"
PRIYA SHARMA,priya@example.com,9876543210,JAIPUR,2026-11-01,52000
  shabd vyas , SHABD@Example.COM ,+91 99506 07983, sagwara ,05/12/2026,"₹45,000"
rahul verma,,9812345678,delhi,15 Jan 2026,NA
Anita Patel,anita@example.com,,Mumbai,01-02-2026,61000
,,,,,
vikram singh,vikram@example.com,9000000001,udaipur,2026/03/10,48000
"""


def main(argv):
    if len(argv) == 3:
        try:
            with open(argv[1], newline="", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
        except OSError as e:
            print(f"Error reading {argv[1]}: {e}")
            return 1
        cleaned, report = clean_rows(rows)
        try:
            with open(argv[2], "w", newline="", encoding="utf-8") as f:
                f.write(rows_to_csv(cleaned))
        except OSError as e:
            print(f"Error writing {argv[2]}: {e}")
            return 1
        print(f"Cleaned {report['input_rows']} -> {report['output_rows']} rows")
        print("Report:", report)
        print(f"Saved to {argv[2]}")
        return 0

    print("AI Data Cleaner - Demo on messy sample data\n")
    print("BEFORE:\n" + SAMPLE)
    rows = list(csv.DictReader(io.StringIO(SAMPLE)))
    cleaned, report = clean_rows(rows)
    print("AFTER:\n" + rows_to_csv(cleaned))
    print("Cleaning report:")
    for k, v in report.items():
        print(f"  {k}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
