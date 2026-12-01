import argparse
import sqlite3
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path
from statistics import mean

from .etl import DEFAULT_DB

TEST_DAYS = 28
MIN_TRAIN_DAYS = 28
FORECAST_DAYS = 7


def daily_sales(database: Path) -> list[tuple[date, int]]:
    with closing(sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True)) as connection:
        rows = connection.execute(
            "SELECT tanggal, SUM(jumlah) FROM transaksi GROUP BY tanggal ORDER BY tanggal"
        ).fetchall()
    if not rows:
        raise ValueError("Database harus memuat minimal satu transaksi.")

    totals = {date.fromisoformat(day): units for day, units in rows}
    first_day, last_day = min(totals), max(totals)
    dates = [first_day + timedelta(days=offset) for offset in range((last_day - first_day).days + 1)]
    return [(day, totals.get(day, 0)) for day in dates]


def fit_weekday_mean(series: list[tuple[date, int]]) -> dict[int, float]:
    units_by_weekday = {weekday: [] for weekday in range(7)}
    for day, units in series:
        units_by_weekday[day.weekday()].append(units)
    return {weekday: mean(units) for weekday, units in units_by_weekday.items()}


def forecast_report(database: Path) -> str:
    series = daily_sales(database)
    if len(series) < MIN_TRAIN_DAYS + TEST_DAYS:
        raise ValueError(f"Prediksi memerlukan rentang data minimal {MIN_TRAIN_DAYS + TEST_DAYS} hari.")

    train, test = series[:-TEST_DAYS], series[-TEST_DAYS:]
    baseline = mean(units for _, units in train)
    weekday_model = fit_weekday_mean(train)
    baseline_mae = mean(abs(units - baseline) for _, units in test)
    weekday_mae = mean(abs(units - weekday_model[day.weekday()]) for day, units in test)

    report = [
        f"Data latih {train[0][0]} hingga {train[-1][0]} ({len(train)} hari)",
        f"Data uji {test[0][0]} hingga {test[-1][0]} ({len(test)} hari)",
        f"MAE rata-rata harian       {baseline_mae:.2f} unit",
        f"MAE model hari dalam pekan {weekday_mae:.2f} unit",
        "",
        "Proyeksi tujuh hari dari model hari dalam pekan yang dilatih ulang dengan seluruh data",
        "tanggal,perkiraan_unit",
    ]
    final_model = fit_weekday_mean(series)
    last_day = series[-1][0]
    for offset in range(1, FORECAST_DAYS + 1):
        day = last_day + timedelta(days=offset)
        report.append(f"{day},{final_model[day.weekday()]:.1f}")
    return "\n".join(report)


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluasi proyeksi unit penjualan harian.")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="Lokasi database SQLite.")
    args = parser.parse_args()
    try:
        print(forecast_report(args.db))
    except (OSError, ValueError, sqlite3.Error) as error:
        parser.exit(1, f"Prediksi gagal. {error}\n")


if __name__ == "__main__":
    main()
