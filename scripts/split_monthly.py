import pandas as pd
import os

PROJECT_ROOT = "D:/flight_bi_project"
DATA_RAW = f"{PROJECT_ROOT}/data/raw"
DATA_MONTHLY = f"{PROJECT_ROOT}/data/monthly"

os.makedirs(DATA_MONTHLY, exist_ok=True)

print("=" * 60)
print("SPLITTING FLIGHTS.CSV INTO MONTHLY FILES")
print("=" * 60)

flights_path = f"{DATA_RAW}/flights.csv"

if not os.path.exists(flights_path):
    print(f"❌ Error: {flights_path} not found!")
    exit(1)

print("Loading flights.csv (this takes 2-5 minutes for 5.8M rows)...")

# Read the CSV with correct column names
df = pd.read_csv(flights_path, low_memory=False)

print(f"Total rows loaded: {len(df):,}")
print(f"Columns: {len(df.columns)} columns found")

# Create a proper date column from YEAR, MONTH, DAY
print("\n📅 Creating date column from YEAR, MONTH, DAY...")
df['FL_DATE'] = pd.to_datetime(df[['YEAR', 'MONTH', 'DAY']])

print(f"Date range: {df['FL_DATE'].min()} to {df['FL_DATE'].max()}")

# Filter for 2015
df_2015 = df[df['YEAR'] == 2015]
print(f"2015 flights: {len(df_2015):,}")

# Split by month
print("\n📁 Creating monthly files...")
for month in range(1, 13):
    month_data = df_2015[df_2015['MONTH'] == month]
    if len(month_data) > 0:
        output_file = f"{DATA_MONTHLY}/flights_2015_{month:02d}.csv"
        month_data.to_csv(output_file, index=False)
        
        # Calculate average departure delay for delayed flights only
        delays = month_data['DEPARTURE_DELAY'].dropna()
        delayed_flights = delays[delays > 0]
        avg_delay = delayed_flights.mean() if len(delayed_flights) > 0 else 0
        pct_delayed = (len(delayed_flights) / len(month_data) * 100) if len(month_data) > 0 else 0
        
        print(f"  Month {month:2d}: {len(month_data):8,} rows, {pct_delayed:.1f}% delayed, Avg delay: {avg_delay:.1f} min")

print("\n" + "=" * 60)
print("✅ MONTHLY FILES CREATED SUCCESSFULLY!")
print("=" * 60)
print(f"\nFiles saved in: {DATA_MONTHLY}/")
print("File pattern: flights_2015_01.csv (January) through flights_2015_12.csv (December)")

# Verify files were created
print("\n📋 Verifying monthly files:")
for month in range(1, 13):
    file_path = f"{DATA_MONTHLY}/flights_2015_{month:02d}.csv"
    if os.path.exists(file_path):
        size_mb = os.path.getsize(file_path) / (1024 * 1024)
        print(f"  ✅ Month {month:2d}: {size_mb:.1f} MB")
    else:
        print(f"  ❌ Month {month:2d}: File missing")