"""Run read-only validation against the restored Olist database via sqlcmd.
Use --self-test without a server. No backup is restored by this program.
"""
import argparse
import csv
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CHECKS = ROOT / "excel/checks"
SQL = ROOT / "sql"
# Map the SELECT columns of 05_business_questions.sql to the Excel reference.
# The optional freight/price ratio in BQ08 is excluded.
FIELDS = {
    "BQ01": ["sales_brl", "orders", "items"], "BQ02": ["sales_brl", "orders"],
    "BQ03": ["sales_brl"], "BQ04": ["sales_brl"], "BQ05": ["sales_brl"],
    "BQ06": ["items"], "BQ07": ["sales_brl", "orders", "aov_brl"],
    "BQ08": ["freight_brl"], "BQ09": ["eligible_orders", "late_orders", "late_rate_pct"],
    "BQ10": ["eligible_orders", "late_orders", "late_rate_pct"],
}


def queries():
    raw = (SQL/"05_business_questions.sql").read_text(encoding="utf-8-sig")
    parts = re.split(r"^-- (BQ\d{2}):[^\n]*\n", raw, flags=re.M)
    result = dict(zip(parts[1::2], parts[2::2]))
    if list(result) != list(FIELDS):
        raise ValueError("Unexpected query list in 05_business_questions.sql")
    for code, statement in result.items():
        if not re.fullmatch(r"\s*SELECT\b[^;]+;\s*", statement, re.I | re.S):
            raise ValueError(f"Expected one SELECT for {code}")
    return result


def parse_rows(code, rows):
    parsed = {}
    for row in rows:
        member = "delivered" if code == "BQ01" else row[0]
        cells = row if code == "BQ01" else row[1:]
        if code == "BQ08":
            cells = cells[:1]
        if len(cells) != len(FIELDS[code]):
            raise ValueError(f"Unexpected columns for {code}")
        for metric, value in zip(FIELDS[code], cells):
            key = code, member, metric
            if key in parsed:
                raise ValueError(f"Duplicate result for {key}")
            parsed[key] = Decimal(value)
    return parsed


def compare(expected, actual):
    rows = []
    for key, benchmark in expected.items():
        value = actual.get(key)
        step = Decimal("0.01") if key[2].endswith(("_brl", "_pct")) else Decimal(1)
        target = benchmark.quantize(step, rounding=ROUND_HALF_UP)
        status = "MISSING" if value is None else "PASS" if value == target else "DIFF"
        if key[2] == "late_rate_pct" and value is not None:
            value /= 100
        rows.append([*key, value, status])
    for key in actual.keys() - expected.keys():
        rows.append([*key, actual[key], "EXTRA"])
    return rows


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--server", default="localhost")
    parser.add_argument("--database", default="Olist_DW_Course")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    with (CHECKS/"prepared_comparison.csv").open(encoding="utf-8-sig") as fp:
        expected = {(r["bq"],r["member"],r["metric"]): Decimal(r["excel_reference"])
                    for r in csv.DictReader(fp)}
    if len(expected) != 426:
        raise ValueError("Missing benchmark data")
    statements = queries()
    if args.self_test:
        fake = {}
        for code, keys in FIELDS.items():
            groups = {}
            for (q, member, metric), v in expected.items():
                if q == code:
                    groups.setdefault(member, {})[metric] = v.quantize(Decimal(".01"), rounding=ROUND_HALF_UP)
            inputs = [([] if code == "BQ01" else [m]) + [str(x[field]) for field in keys]
                      + (["0.00"] if code == "BQ08" else []) for m,x in groups.items()]
            fake.update(parse_rows(code, reversed(inputs)))
        if not all(r[-1]=="PASS" for r in compare(expected, fake)):
            raise ValueError("Ordering test failed")
        fake.pop(("BQ01","delivered","items"))
        fake[("BQ01","delivered","orders")] += 1
        fake[("BQ10","XX","late_orders")] = 0
        if {r[-1] for r in compare(expected,fake)} != {"PASS","MISSING","DIFF","EXTRA"}:
            raise ValueError("Difference test failed")
        print("PASS: 10 SELECTs, 426 reference values, swapped order, missing, different and extra keys. Offline only.")
        return 0

    def execute(statement):
        cmd = ["sqlcmd","-S",args.server,"-d",args.database,"-E","-b","-l","8","-t","90",
               "-h","-1","-W","-s","|","-w","4096","-f","65001","-Q","SET NOCOUNT ON;\n"+statement]
        proc = subprocess.run(cmd, capture_output=True)
        if proc.returncode:
            raise RuntimeError((proc.stderr + proc.stdout).decode("utf8", errors="replace"))
        return [[c.strip() for c in line.split("|")] for line in
                proc.stdout.decode("utf-8-sig").splitlines() if line.strip()]

    control = execute("""SELECT COUNT_BIG(*), COUNT(DISTINCT order_id),
          SUM(price),SUM(freight_value) FROM dbo.FactSales;""")
    if len(control)!=1 or list(map(Decimal, control[0])) != list(map(Decimal, ["112650","98666","13591643.70","2251909.54"])):
        raise ValueError(f"FactSales totals differ: {control}. Check 04_validate_data_warehouse.sql first.")
    actual = {}
    for code, query in statements.items():
        actual.update(parse_rows(code, execute(query)))
    results = compare(expected, actual)
    out = CHECKS/"sql_server_results.csv"
    with out.open("w", encoding="utf-8-sig", newline="") as fp:
        writer = csv.writer(fp)
        writer.writerow(["bq","member","metric","sql_value_for_excel","status"])
        writer.writerows(results)
    issues = [r for r in results if r[-1]!="PASS"]
    print(f"{len(issues)} differences. {out}")
    return int(bool(issues))


if __name__ == "__main__":
    sys.exit(run())
