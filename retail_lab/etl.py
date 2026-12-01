import argparse
import csv
import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

DEFAULT_CSV = Path(__file__).resolve().parents[1] / "data" / "transaksi.csv"
DEFAULT_DB = Path("build/retail.sqlite")
COLUMNS = ("id_transaksi", "tanggal", "kanal", "kategori", "jumlah", "harga_satuan")
CREATE_TABLE = """
    CREATE TABLE IF NOT EXISTS transaksi (
        id_transaksi TEXT PRIMARY KEY NOT NULL,
        tanggal TEXT NOT NULL,
        kanal TEXT NOT NULL,
        kategori TEXT NOT NULL,
        jumlah INTEGER NOT NULL CHECK (jumlah > 0),
        harga_satuan INTEGER NOT NULL CHECK (harga_satuan > 0)
    )
"""


def read_transactions(source: Path) -> list[tuple[str, str, str, str, int, int]]:
    records = []
    seen_ids = set()
    with source.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if tuple(next(reader, ())) != COLUMNS:
            raise ValueError("Header CSV harus mengikuti urutan " + ", ".join(COLUMNS))

        for row in reader:
            try:
                transaction_id, day, channel, category, units, price = (value.strip() for value in row)
                if not all((transaction_id, channel, category)):
                    raise ValueError("ID transaksi, kanal, dan kategori wajib diisi.")
                if transaction_id in seen_ids:
                    raise ValueError(f"ID transaksi duplikat ({transaction_id}).")
                if date.fromisoformat(day).isoformat() != day:
                    raise ValueError("Gunakan format tanggal YYYY-MM-DD.")
                quantity, unit_price = int(units), int(price)
                if quantity < 1 or unit_price < 1:
                    raise ValueError("Jumlah dan harga satuan harus bilangan bulat positif.")
            except ValueError as error:
                raise ValueError(f"Baris {reader.line_num} bermasalah. {error}") from error

            seen_ids.add(transaction_id)
            records.append((transaction_id, day, channel, category, quantity, unit_price))

    if not records:
        raise ValueError("CSV harus memuat minimal satu transaksi.")
    return records


def import_transactions(source: Path, database: Path) -> int:
    records = read_transactions(source)
    database.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(database)) as connection, connection:
        connection.execute("BEGIN")
        connection.execute(CREATE_TABLE)
        connection.execute("DELETE FROM transaksi")
        connection.executemany(
            "INSERT INTO transaksi (id_transaksi, tanggal, kanal, kategori, jumlah, harga_satuan) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            records,
        )
    return len(records)


def main() -> None:
    parser = argparse.ArgumentParser(description="Validasi CSV dan impor transaksi ke SQLite.")
    parser.add_argument("--input", type=Path, default=DEFAULT_CSV, help="Lokasi CSV transaksi.")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="Lokasi database SQLite.")
    args = parser.parse_args()
    try:
        count = import_transactions(args.input, args.db)
    except (OSError, ValueError, OverflowError, csv.Error, sqlite3.Error) as error:
        parser.exit(1, f"Impor gagal. {error}\n")
    print(f"{count} transaksi disimpan di {args.db}.")


if __name__ == "__main__":
    main()
