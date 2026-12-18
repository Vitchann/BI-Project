"""Reconcile the official SSIS CSV with Excel benchmarks using independent SQL in memory.
Run from the repo: python excel/verify_prepared.py [--ref origin/main]
No SQL Server connection and no changes to the source data.
"""
import argparse
import csv
from datetime import date
from decimal import Decimal
import hashlib
import io
from pathlib import Path
import sqlite3
import subprocess

ROOT = Path(__file__).resolve().parents[1]
CSV = "data/processed/olist_prepared.csv"
OUT = ROOT / "excel/checks"
QUERIES = [
    "'delivered',sum(cents),count(distinct id),count(*) FROM delivered",
    "ym,sum(cents),count(distinct id) FROM delivered GROUP BY ym",
    "cat,sum(cents) FROM delivered GROUP BY cat ORDER BY 2 DESC,1 LIMIT 10",
    "state,sum(cents) FROM delivered GROUP BY state",
    "seller,sum(cents) FROM delivered GROUP BY seller ORDER BY 2 DESC,1 LIMIT 10",
    "cat,count(*) FROM delivered GROUP BY cat",
    "state,sum(cents),count(distinct id) FROM delivered GROUP BY state",
    "state,sum(freight) FROM delivered GROUP BY state",
    "ym,count(distinct case when late=1 then id end),count(distinct id) FROM delivered WHERE late IS NOT NULL GROUP BY ym",
    "state,count(distinct case when late=1 then id end),count(distinct id) FROM delivered WHERE late IS NOT NULL GROUP BY state",
]


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def records(raw):
    rows = csv.DictReader(io.TextIOWrapper(io.BytesIO(raw), encoding="utf-8-sig", newline=""), delimiter=";")
    require(len(rows.fieldnames) == 24, "Expected 24 columns")
    for i, r in enumerate(rows, 2):
        purchased = r["order_purchase_timestamp"][:10]
        actual = r["order_delivered_customer_date"][:10]
        due = r["order_estimated_delivery_date"][:10]
        require(purchased == r["order_date"] and purchased[:7] == r["year_month"], f"Date at {i}")
        delivered = r["order_status"] == "delivered"
        late, gap, outcome = None, "", "Not eligible"
        if delivered and actual and due:
            days = (date.fromisoformat(actual) - date.fromisoformat(due)).days
            gap, late = str(days), int(days > 0)
            outcome = "Late" if late else "On time"
        require((gap, outcome) == (r["delay_days"], r["delivery_outcome"]), f"Outcome at {i}")
        yield (r["order_id"], int(r["order_item_id"]), r["customer_unique_id"], purchased, purchased[:7],
               r["product_category_name_english"], r["customer_state"], r["seller_id"],
               int(Decimal(r["price"])*100), int(Decimal(r["freight_value"])*100), late, delivered)


def verify(ref=None):
    if ref:
        commit = subprocess.check_output(["git", "rev-parse", "--verify", "--end-of-options", ref+"^{commit}"],
                                         cwd=ROOT, text=True).strip()
        raw = subprocess.check_output(["git", "show", commit + ":" + CSV], cwd=ROOT)
    else:
        raw = (ROOT / CSV).read_bytes()
    print("Source SHA256", hashlib.sha256(raw).hexdigest())
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE lines(id,item,customer,purchased,ym,cat,state,seller,cents,freight,late,ok,primary key(id,item))")
    db.executemany("INSERT INTO lines VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", records(raw))
    db.execute("CREATE VIEW delivered AS SELECT * FROM lines WHERE ok=1")
    totals = db.execute("SELECT count(*),count(distinct id),sum(cents),sum(freight) FROM lines").fetchone()
    require(totals == (112650,98666,1359164370,225190954), str(totals))
    output = []
    for num, query in enumerate(QUERIES, 1):
        code = f"BQ{num:02}"
        got = {r[0]: list(r[1:]) for r in db.execute("SELECT " + query)}
        with (OUT / (code+".csv")).open(encoding="utf-8-sig") as fp:
            reader = csv.reader(fp)
            fields = next(reader)[1:]
            expected = {row[0]: row[1:] for row in reader}
        require(got.keys() == expected.keys(), f"Different groups in {code}")
        for key, values in expected.items():
            calc = [Decimal(n) for n in got[key]]
            if num in (1,2,3,4,5,7,8):
                calc[0] /= 100
            if num == 7:
                calc.append(calc[0]/calc[1])
            elif num >= 9:
                calc.append(100*calc[0]/calc[1])
            for field, value, actual in zip(fields, values, calc, strict=True):
                places = 6 if field.endswith("_pct") else 4 if field == "aov_brl" else 2 if field.endswith("_brl") else 0
                require(abs(Decimal(value)-actual) <= Decimal("0.5").scaleb(-places), f"{code} {key} {field}")
                output.append([code, key, field, value, f"{actual:.{places}f}"])
        print(code, len(expected), "groups matched")
    rfm = {r[0]:r[1:] for r in db.execute("""SELECT customer,
            CAST(1+julianday((SELECT max(purchased) FROM delivered))-julianday(max(purchased)) AS INTEGER),
            count(distinct id),sum(cents) FROM delivered GROUP BY customer""")}
    require(len(rfm)==93358, "Customer count")
    with (ROOT/"data_mining/kmeans/outputs/rfm_data.csv").open(encoding="utf-8-sig") as fp:
        for r in csv.DictReader(fp):
            require(rfm.pop(r["customer_unique_id"]) == (int(r["Recency"]), int(r["Frequency"]),
                    int(Decimal(r["Monetary"])*100)), "RFM mismatch")
    require(not rfm, "Missing RFM rows")
    db.close()
    with (OUT/"prepared_comparison.csv").open("w", newline="", encoding="utf-8-sig") as fp:
        w = csv.writer(fp)
        w.writerow(["bq","member","metric","excel_reference","ssis_csv"])
        w.writerows(output)
    print(len(output), "metrics and 93358 RFM rows matched")


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--ref", help="read a committed CSV, e.g. origin/main")
    verify(args.parse_args().ref)
