"""
create_sample_data.py — Bootstrap script (run once).
Generates data.xlsx with 5 sample records as specified in spec §8.
Run: python create_sample_data.py
"""

import openpyxl

SAMPLE_ROWS = [
    ("ID",    "Name",            "Email",               "Phone"),
    ("ID001", "Alice Johnson",   "alice@example.com",   "9876543210"),
    ("ID002", "Bob Smith",       "bob@example.com",     "9123456789"),
    ("ID003", "Carol Williams",  "carol@example.com",   "9234567890"),
    ("ID004", "David Brown",     "david@example.com",   "9345678901"),
    ("ID005", "Eva Davis",       "eva@example.com",     "9456789012"),
]


def create_sample_data(output_path: str = "data.xlsx") -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Sheet1"

    for row in SAMPLE_ROWS:
        ws.append(list(row))

    wb.save(output_path)
    print(f"Sample data written to: {output_path}")


if __name__ == "__main__":
    create_sample_data()
