
from pathlib import Path
import numpy as np
import pandas as pd

# File paths
BASE_DIR = Path(__file__).parent

INPUT_FILE = BASE_DIR / "Nassau Candy Distributor.csv"
OUTPUT_FILE = BASE_DIR / "Nassau Candy Distributor - Adjusted.csv"

# Load original data
df = pd.read_csv(INPUT_FILE)

print("Original dataset loaded:", len(df), "rows")

# Required columns
required = ["Order Date", "Ship Date", "Shipping Lead Time", "Ship Mode"]

for column in required:
    if column not in df.columns:
        raise ValueError(f"Missing column: {column}")

# Parse Order Date
order_dates = pd.to_datetime(
    df["Order Date"].astype(str).str.strip(),
    format="%d-%m-%Y",
    errors="coerce"
)

if order_dates.isna().any():
    raise ValueError("Some Order Date values are invalid.")

# Preserve original data without modifying it
df["Original Ship Date"] = df["Ship Date"]
df["Original Shipping Lead Time"] = df["Shipping Lead Time"]

# Proposed simulated ranges by shipping mode
mode_ranges = {
    "Same Day": (0, 0),
    "First Class": (3, 5),
    "Second Class": (5, 7),
    "Standard Class": (10, 14)
}

rng = np.random.default_rng(42)

adjusted_days = pd.Series(index=df.index, dtype="int64")

# Generate reproducible adjusted values
for mode, (minimum, maximum) in mode_ranges.items():

    mask = df["Ship Mode"].astype(str).str.strip() == mode

    adjusted_days.loc[mask] = rng.integers(
        minimum,
        maximum + 1,
        size=mask.sum()
    )

# Check for unexpected shipping modes
if adjusted_days.isna().any():
    unknown_modes = df.loc[
        adjusted_days.isna(), "Ship Mode"
    ].unique()

    raise ValueError(f"Unexpected shipping modes: {unknown_modes}")

adjusted_days = adjusted_days.astype(int)

# Create separate adjusted columns
df["Adjusted Shipping Lead Time"] = adjusted_days

adjusted_ship_dates = (
    order_dates + pd.to_timedelta(adjusted_days, unit="D")
)

df["Adjusted Ship Date"] = adjusted_ship_dates.dt.strftime(
    "%d-%m-%Y"
)

# Save a separate dataset
df.to_csv(OUTPUT_FILE, index=False)

# Display results
print("\nAdjusted dataset created successfully!")
print("Total rows:", len(df))
print("Minimum lead time:", adjusted_days.min())
print("Maximum lead time:", adjusted_days.max())
print("Average lead time:", round(adjusted_days.mean(), 2))

print("\nMode-wise average lead time:")
print(df.groupby("Ship Mode")["Adjusted Shipping Lead Time"].mean())

print("\nSaved file:", OUTPUT_FILE.name)
print("Original CSV remains unchanged.")
