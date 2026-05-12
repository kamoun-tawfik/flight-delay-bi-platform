import pandas as pd
import pyodbc
import os
from datetime import datetime
import numpy as np

PROJECT_ROOT = "D:/flight_bi_project"
DATA_RAW = f"{PROJECT_ROOT}/data/raw"

conn_str = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=flight_raw;"
    "UID=sa;"
    "PWD=YourStrong!Password123"
)

def clean_value(val):
    """Safely convert any value to string or None"""
    if val is None:
        return None
    if pd.isna(val):
        return None
    if val == '' or val == 'NA' or val == 'NaN' or val == 'nan':
        return None
    if isinstance(val, float) and np.isnan(val):
        return None
    return str(val)[:500]  # Truncate to 500 chars max

def safe_get(row, key, default=''):
    """Safely get value from row dict"""
    try:
        val = row.get(key, default)
        if isinstance(val, dict):
            return default
        return val
    except:
        return default

def load_ourairports():
    print("Loading OurAirports data...")
    file_path = f"{DATA_RAW}/ourairports.csv"
    
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        return
    
    # Read CSV with proper error handling
    df = pd.read_csv(file_path, dtype=str, keep_default_na=False, low_memory=False)
    print(f"Found {len(df):,} airports worldwide")
    
    conn = pyodbc.connect(conn_str)
    cursor = conn.cursor()
    
    inserted = 0
    errors = 0
    
    for idx, row in df.iterrows():
        try:
            # Extract values safely
            id_val = clean_value(safe_get(row, 'id'))
            ident_val = clean_value(safe_get(row, 'ident'))
            type_val = clean_value(safe_get(row, 'type'))
            name_val = clean_value(safe_get(row, 'name'))
            latitude_val = clean_value(safe_get(row, 'latitude_deg'))
            longitude_val = clean_value(safe_get(row, 'longitude_deg'))
            elevation_val = clean_value(safe_get(row, 'elevation_ft'))
            continent_val = clean_value(safe_get(row, 'continent'))
            iso_country_val = clean_value(safe_get(row, 'iso_country'))
            iso_region_val = clean_value(safe_get(row, 'iso_region'))
            municipality_val = clean_value(safe_get(row, 'municipality'))
            scheduled_service_val = clean_value(safe_get(row, 'scheduled_service'))
            gps_code_val = clean_value(safe_get(row, 'gps_code'))
            iata_code_val = clean_value(safe_get(row, 'iata_code'))
            local_code_val = clean_value(safe_get(row, 'local_code'))
            home_link_val = clean_value(safe_get(row, 'home_link'))
            wikipedia_link_val = clean_value(safe_get(row, 'wikipedia_link'))
            keywords_val = clean_value(safe_get(row, 'keywords'))
            
            cursor.execute("""
                INSERT INTO raw_airports_ourairports (
                    id, ident, type, name, latitude_deg, longitude_deg, elevation_ft,
                    continent, iso_country, iso_region, municipality, scheduled_service,
                    gps_code, iata_code, local_code, home_link, wikipedia_link, keywords, load_timestamp
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, 
                id_val, ident_val, type_val, name_val,
                latitude_val, longitude_val, elevation_val,
                continent_val, iso_country_val, iso_region_val, municipality_val,
                scheduled_service_val,
                gps_code_val, iata_code_val, local_code_val,
                home_link_val, wikipedia_link_val, keywords_val,
                datetime.now()
            )
            inserted += 1
            
            if inserted % 5000 == 0:
                conn.commit()
                print(f"  Inserted {inserted:,} rows...")
                
        except Exception as e:
            errors += 1
            if errors <= 10:  # Only print first 10 errors
                print(f"  Error on row {idx}: {str(e)[:100]}")
            continue
    
    conn.commit()
    cursor.close()
    conn.close()
    print(f"✅ Loaded {inserted:,} airports (Errors: {errors})")

if __name__ == "__main__":
    load_ourairports()