"""Summarise every weather file in a folder into fire-weather indicators and log each run.
Run from the repository root:
    uv run month-03/week-13/my_batch.py
"""
import logging
from pathlib import Path
p = Path("Starterdata/raw/yankari_weather")
print(p.resolve(), p.exists(), [f.name for f in p.glob("*")]) #Initial check if the file exists in the path

import pandas as pd

INPUT_FOLDER = Path(r"C:\Users\tadeo\Downloads\GeoDev_Lab\Geoclean_New\Forest-Fire-Risk-Environmental-Monitoring-System-for-Yankari-Game-Reserve-Bauchi-State-Nigeria\month-03\week-13\yankari_weather")
SUMMARY_FILE = Path("month-03/week-13/my_batch_summary.csv")
LOG_FILE = Path("month-03/week-13/my_batch_run.log")
REQUIRED = ["YEAR", "DOY", "T2M", "RH2M", "WS2M"]
LOW_RH = 25      # % humidity counted as dry air (my own threshold)
HIGH_WIND = 4.0  # m/s counted as strong wind (my own threshold)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler(LOG_FILE), logging.StreamHandler()],
)
    
def summarise(path):
    table = pd.read_csv(path, sep=None, engine="python")
    missing = set(REQUIRED) - set(table.columns)
    if missing:
        raise ValueError(f"missing columns: {sorted(missing)}")
    table = table.replace(-999, pd.NA).dropna(subset=["T2M", "RH2M", "WS2M"])
    if table.empty:
        raise ValueError("no valid rows after removing -999")
    for col in ["T2M", "RH2M", "WS2M"]:
        table[col] = table[col].astype(float)
    if not table["RH2M"].between(0, 100).all():
        logging.warning("%s: humidity outside 0-100", path.name)
    dates = pd.to_datetime(table["YEAR"].astype(str)) + pd.to_timedelta(table["DOY"] - 1, unit="D")
    if (dates.diff().dropna() != pd.Timedelta(days=1)).any():
        logging.warning("%s: gaps in the daily record", path.name)
    dry_windy = (table["RH2M"] < LOW_RH) & (table["WS2M"] > HIGH_WIND)
    return {
        "file": path.name, "status": "done", "days": len(table),
        "start": dates.min().date(), "end": dates.max().date(),
        "mean_temp": round(table["T2M"].mean(), 1),
        "min_rh": round(table["RH2M"].min(), 1),
        "low_rh_days": int((table["RH2M"] < LOW_RH).sum()),
        "windy_days": int((table["WS2M"] > HIGH_WIND).sum()),
        "dry_and_windy_days": int(dry_windy.sum()),
    }

def main():
    if not INPUT_FOLDER.exists():
        logging.error("Input folder not found: %s", INPUT_FOLDER.resolve())
        return
    files = sorted(INPUT_FOLDER.glob("*.csv"))
    logging.info("Found %d files in %s", len(files), INPUT_FOLDER)
    results = []
    for path in files:
        try:
            row = summarise(path)
            logging.info("Summarised %s: %d days", path.name, row["days"])
            results.append(row)
        except Exception as error:
            logging.error("Failed on %s: %s", path.name, error)
            results.append({"file": path.name, "status": "failed"})
    summary = pd.DataFrame(results)
    summary.to_csv(SUMMARY_FILE, index=False)
    print(summary)

if __name__ == "__main__":
    main()