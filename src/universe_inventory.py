"""Count observed archive codes, pricing candidates and actual holdings by year."""
import argparse
import re
from pathlib import Path
from zipfile import ZipFile

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INTRADAY = re.compile(r"(sh|sz)(\d{6})(?:_\d{4})?\.csv", re.I)


def intraday_codes(folder, year):
    annual = folder / f"{year}_5min.zip"
    files = [annual] if annual.exists() else sorted(folder.glob(f"{year}-??/*_5min.zip"))
    codes = set()
    for path in files:
        with ZipFile(path) as archive:
            for member in archive.infolist():
                match = INTRADAY.fullmatch(member.filename.rsplit("/", 1)[-1])
                if match and member.file_size:
                    exchange, number = match.groups()
                    codes.add(f"{number}.{exchange.upper()}")
    return codes, len(files)


def build(folder):
    prices = pd.read_csv(ROOT / "results/monthly.csv").set_index("month")
    trades = pd.read_csv(ROOT / "results/implementation_monthly.csv")
    held = trades.query("portfolio == 'middle' and rule == 'sqrt'").set_index("month")
    with ZipFile(folder / "A股数据/股票日线/股票全量数据.zip") as archive:
        members = {Path(name).stem for name in archive.namelist() if name.endswith(".csv")}
    stock_codes = {code for code in members if re.fullmatch(r"\d{6}\.(SH|SZ)", code)}
    rows = []
    for year in sorted({int(month[:4]) for month in prices.index}):
        month = f"{year}-12"
        codes, archives = intraday_codes(folder, year)
        rows.append(dict(year=year, december_pricing_names=int(prices.at[month, "names"]),
                         december_funded_names=int(held.at[month, "count"]),
                         five_minute_archives=archives,
                         five_minute_unique_numeric_SH_SZ_in_daily=len(codes & stock_codes) if archives else None))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive_folder", type=Path)
    table = build(parser.parse_args().archive_folder).convert_dtypes()
    table.to_csv(ROOT / "results/universe_inventory_annual.csv", index=False)
