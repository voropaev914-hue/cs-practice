

import csv
from datetime import datetime
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "source.csv"


def parse_int(value):
    return int(value)


def parse_float(value):
    return float(value)


def parse_date(value):
    return datetime.strptime(value, "%Y-%m-%d").date()


def load_rows(path=DATA_PATH):
    rows = []
    with open(path, encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            rows.append(
                {
                    "order_id": parse_int(row["order_id"]),
                    "date": parse_date(row["date"]),
                    "city": row["city"].strip(),
                    "category": row["category"].strip(),
                    "product": row["product"].strip(),
                    "price": parse_float(row["price"]),
                    "quantity": parse_int(row["quantity"]),
                }
            )
    return rows


if __name__ == "__main__":
    data = load_rows()
    print(f"Прочитано строк: {len(data)}")
    print("Первая строка:", data[0])
