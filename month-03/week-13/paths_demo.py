from pathlib import Path

folder = Path("Starterdata/raw/lga_facilities")
print("Folder exists:", folder.exists())

for path in sorted(folder.glob("*.csv")):
    print(path.name, "| stem:", path.stem, "| suffix:", path.suffix)
output = Path("Starterdata/processed") / "lga_points"
output.mkdir(parents=True, exist_ok=True)
print("Output folder ready:", output)