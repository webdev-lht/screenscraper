import os
import csv
import time
import re

import pyautogui
import pytesseract
import keyboard
from PIL import Image


# ---------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------

# Path to Tesseract on Windows
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# Region of screen to capture (x, y, width, height)
# ⚠️ Replace with REAL coordinates after testing debug_capture.png
REGION = (15, 325, 1000, 194)

# Output file
CSV_FILE = "har_owners_output.csv"


# ---------------------------------------------------------
# CSV SETUP
# ---------------------------------------------------------

def ensure_csv_header():
    """Create CSV with header if not exists."""
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "No",
                "MLS No",
                "Property Address",
                "Company Name",
                "Owner First Name",
                "Owner Middle Name",
                "Owner Last Name",
                "Home Street Address",
                "City",
                "State",
                "Zip5"
            ])


# ---------------------------------------------------------
# TEXT PARSING UTILITIES
# ---------------------------------------------------------

def extract_value(label, text):
    """Extract value after a label, using same line or next line."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if label in line:
            # same line
            after = line.split(label, 1)[1].strip()
            if after:
                return after
            # next line
            if i + 1 < len(lines):
                return lines[i+1].strip()
    return ""


def split_name(full):
    """Split name into (company, first, middle, last)."""
    if not full:
        return "", "", "", ""

    company_keywords = ["LLC", "INC", "CORP", "LP", "LTD", "CO.", "COMPANY", "PROPERTIES"]
    upper = full.upper()

    # company name detection
    if any(w in upper for w in company_keywords):
        return full.strip(), "", "", ""

    parts = full.strip().split()
    if len(parts) == 1:
        return "", parts[0], "", ""
    if len(parts) == 2:
        return "", parts[0], "", parts[1]

    first = parts[0]
    last = parts[-1]
    middle = " ".join(parts[1:-1])
    return "", first, middle, last


def parse_city_state(value):
    """Convert 'Georgetown Tx' → ('Georgetown', 'TX')"""
    if not value:
        return "", ""
    parts = value.split()
    if len(parts) == 1:
        return parts[0], ""
    return " ".join(parts[:-1]), parts[-1].upper()


# ---------------------------------------------------------
# MAIN OCR SCRAPER
# ---------------------------------------------------------

def capture_owner_info():
    """OCR the Owner Info region and append parsed values to CSV."""
    try:
        # screen capture
        img = pyautogui.screenshot(region=REGION)

        # save debug for verification
        img.save("debug_capture.png")

        raw = pytesseract.image_to_string(img)

        print("\n--- RAW OCR TEXT ---")
        print(raw)
        print("---------------------")

        # Extract fields
        owner1 = extract_value("Owner Name:", raw)
        owner2 = extract_value("Owner Name 2:", raw)
        tax_address = extract_value("Tax Billing Address:", raw)
        city_state = extract_value("Tax Billing City & State:", raw)
        zip_code = extract_value("Tax Billing Zip:", raw)

        # Parse name
        company, first, mid, last = split_name(owner1)

        # If it's company, blank out personal fields
        if company:
            first = mid = last = ""

        # parse city/state
        city, state = parse_city_state(city_state)

        # extract first 5 digits of ZIP
        zip5_match = re.findall(r"\d{5}", zip_code)
        zip5 = zip5_match[0] if zip5_match else ""

        # MLS and property address left to user to fill
        mls = ""
        prop = ""

        # determine row number
        if os.path.exists(CSV_FILE):
            with open(CSV_FILE, "r", encoding="utf-8") as f:
                lines = f.readlines()
                row_no = len(lines)  # includes header
        else:
            row_no = 1

        row = [
            row_no,
            mls,
            prop,
            company,
            first,
            mid,
            last,
            tax_address,
            city,
            state,
            zip5
        ]

        print("Parsed:", row)

        # append row
        with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(row)

        print(f"✔ Row {row_no} saved.\n")

    except Exception as e:
        print("❌ ERROR in capture_owner_info:", e)


# ---------------------------------------------------------
# HOTKEY LOOP
# ---------------------------------------------------------

def main():
    print("HAR OCR Scraper Ready")
    print("Press **F8** → capture Owner Info from screen")
    print("Press **ESC** → exit\n")

    ensure_csv_header()

    while True:
        if keyboard.is_pressed("F8"):
            # prevent rapid multi-trigger
            while keyboard.is_pressed("F8"):
                time.sleep(0.1)

            capture_owner_info()

        if keyboard.is_pressed("esc"):
            print("Exiting…")
            break

        time.sleep(0.1)


if __name__ == "__main__":
    main()
