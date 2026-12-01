import argparse
import csv
import sqlite3
from contextlib import closing
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from .etl import DEFAULT_DB

QUERY_PATH = Path(__file__).with_name("laporan_penjualan.sql")


def sales_report(database: Path) -> str:
    query = QUERY_PATH.read_text(encoding="utf-8")
    with closing(sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True)) as connection:
        result = connection.execute(query)
        output = StringIO(newline="")
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow([column[0] for column in result.description])
        writer.writerows(result)
    return output.getvalue()


def main() -> None:
    parser = argparse.ArgumentParser(description="Hitung KPI penjualan bulanan dalam format CSV.")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="Lokasi database SQLite.")
    parser.add_argument("--output", type=Path, help="Lokasi ekspor CSV. Default ke terminal.")
    args = parser.parse_args()
    try:
        report = sales_report(args.db)
        if args.output:
            if args.output.resolve() == args.db.resolve():
                raise ValueError("Pilih lokasi ekspor yang berbeda dari file database.")
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(dir=args.output.parent) as staging_directory:
                staged_report = Path(staging_directory) / "kpi.csv"
                staged_report.write_text(report, encoding="utf-8", newline="\n")
                staged_report.replace(args.output)
            print(f"Laporan KPI disimpan di {args.output}.")
        else:
            print(report, end="")
    except (OSError, ValueError, sqlite3.Error) as error:
        parser.exit(1, f"Laporan gagal dibuat. {error}\n")


if __name__ == "__main__":
    main()
