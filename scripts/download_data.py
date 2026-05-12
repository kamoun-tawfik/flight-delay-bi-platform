import requests
import os
import csv
from datetime import datetime

os.makedirs('C:/flight_bi_project/data/raw', exist_ok=True)

print("=" * 60)
print("Downloading OurAirports Data Only")
print("=" * 60)

# Download OurAirports data

def download_ourairports():
    print("\n🌍 Downloading OurAirports database...")
    url = "https://davidmegginson.github.io/ourairports-data/airports.csv"
    
    try:
        response = requests.get(url, timeout=60)
        if response.status_code == 200:
            filepath = 'C:/flight_bi_project/data/raw/ourairports.csv'
            with open(filepath, 'wb') as f:
                f.write(response.content)
            
            # Count rows without pandas
            with open(filepath, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                row_count = sum(1 for row in reader) - 1  # Subtract header
            
            file_size_mb = os.path.getsize(filepath) / (1024 * 1024)
            
            print(f"  ✅ Downloaded successfully!")
            print(f"  📊 File: ourairports.csv")
            print(f"  📋 Total airports: {row_count:,}")
            print(f"  📋 Size: {file_size_mb:.1f} MB")
            
            # Count IATA codes
            with open(filepath, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                iata_count = sum(1 for row in reader if row.get('iata_code'))
            
            print(f"  📋 Airports with IATA codes: {iata_count:,}")
            
            return True
        else:
            print(f"  ❌ Download failed: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False

# =============================================
# Verify Kaggle files are present
# =============================================

def verify_kaggle_files():
    print("\n" + "=" * 60)
    print("Verifying Kaggle Datasets")
    print("=" * 60)
    
    kaggle_files = {
        'flights.csv': 'Main flight data',
        'airlines.csv': 'Airline codes',
        'airports.csv': 'US airports'
    }
    
    all_present = True
    
    for filename, description in kaggle_files.items():
        filepath = f'D:/flight_bi_project/data/raw/{filename}'
        if os.path.exists(filepath):
            size_mb = os.path.getsize(filepath) / (1024 * 1024)
            
            # Show row count for small files without pandas
            if filename != 'flights.csv':
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        row_count = sum(1 for line in f) - 1
                    print(f"  ✅ {filename}: {size_mb:.1f} MB - {row_count:,} rows")
                except:
                    print(f"  ✅ {filename}: {size_mb:.1f} MB")
            else:
                print(f"  ✅ {filename}: {size_mb:.1f} MB")
        else:
            print(f"  ❌ {filename}: MISSING - {description}")
            all_present = False
    
    return all_present

# =============================================
# Summary
# =============================================

def show_summary():
    print("\n" + "=" * 60)
    print("DATA SUMMARY")
    print("=" * 60)
    
    raw_dir = 'C:/flight_bi_project/data/raw'
    
    if os.path.exists(raw_dir):
        files = [f for f in os.listdir(raw_dir) if f.endswith('.csv')]
        print(f"\nFiles in {raw_dir}:")
        for file in sorted(files):
            filepath = os.path.join(raw_dir, file)
            size_mb = os.path.getsize(filepath) / (1024 * 1024)
            print(f"  📁 {file}: {size_mb:.1f} MB")
    else:
        print(f"\n❌ Directory not found: {raw_dir}")
    
    print("\n" + "=" * 60)
    print("NEXT STEPS")
    print("=" * 60)
    print("""
1. Run split_monthly.py to split flights.csv into monthly files:
   python scripts/split_monthly.py

2. Then proceed to database creation and ETL steps.
""")

# =============================================
# Main
# =============================================

if __name__ == "__main__":
    # Download OurAirports
    download_ourairports()
    
    # Verify Kaggle files
    kaggle_ok = verify_kaggle_files()
    
    if not kaggle_ok:
        print("\n⚠️  Warning: Some Kaggle files are missing!")
        print("Please ensure these files are in C:/flight_bi_project/data/raw/")
        print("  - flights.csv")
        print("  - airlines.csv")
        print("  - airports.csv")
    
    # Show summary
    show_summary()