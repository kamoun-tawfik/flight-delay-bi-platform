import pandas as pd
import pyodbc
import os
from datetime import datetime

PROJECT_ROOT = "D:/flight_bi_project"
DATA_RAW = f"{PROJECT_ROOT}/data/raw"
DATA_MONTHLY = f"{PROJECT_ROOT}/data/monthly"

conn_str = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=flight_raw;"
    "UID=sa;"
    "PWD=YourStrong!Password123"
)

def clean_value(val, max_length=None):
    """Convert any value to string or None for SQL NULL, optionally truncate"""
    if val is None:
        return None
    if pd.isna(val):
        return None
    if val == '' or val == 'NA' or val == 'NaN' or val == 'nan':
        return None
    if isinstance(val, (int, float)):
        if pd.isna(val):
            return None
        val = str(val)
    result = str(val)
    if max_length and len(result) > max_length:
        result = result[:max_length]
    return result

def table_is_empty(table_name):
    """Check if table is empty"""
    conn = pyodbc.connect(conn_str)
    cursor = conn.cursor()
    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = cursor.fetchone()[0]
    cursor.close()
    conn.close()
    return count == 0

def load_airlines():
    if not table_is_empty("raw_airlines"):
        print("⚠️ raw_airlines already has data, skipping...")
        return
    print("\n📋 Loading airlines...")
    file_path = f"{DATA_RAW}/airlines.csv"
    df = pd.read_csv(file_path)
    conn = pyodbc.connect(conn_str)
    cursor = conn.cursor()
    for _, row in df.iterrows():
        cursor.execute("""
            INSERT INTO raw_airlines (IATA_CODE, AIRLINE, load_timestamp)
            VALUES (?, ?, ?)
        """, clean_value(row['IATA_CODE']), clean_value(row['AIRLINE']), datetime.now())
    conn.commit()
    cursor.close()
    conn.close()
    print(f"  ✅ Loaded {len(df)} airlines")

def load_airports_kaggle():
    if not table_is_empty("raw_airports_kaggle"):
        print("⚠️ raw_airports_kaggle already has data, skipping...")
        return
    print("\n📋 Loading Kaggle airports...")
    file_path = f"{DATA_RAW}/airports.csv"
    df = pd.read_csv(file_path)
    conn = pyodbc.connect(conn_str)
    cursor = conn.cursor()
    for _, row in df.iterrows():
        cursor.execute("""
            INSERT INTO raw_airports_kaggle (IATA_CODE, AIRPORT, CITY, STATE, COUNTRY, LATITUDE, LONGITUDE, load_timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, 
            clean_value(row['IATA_CODE']), 
            clean_value(row['AIRPORT']), 
            clean_value(row['CITY']), 
            clean_value(row['STATE']), 
            clean_value(row['COUNTRY']),
            clean_value(row['LATITUDE']), 
            clean_value(row['LONGITUDE']), 
            datetime.now())
    conn.commit()
    cursor.close()
    conn.close()
    print(f"  ✅ Loaded {len(df)} airports")

def load_ourairports():
    if not table_is_empty("raw_airports_ourairports"):
        print("⚠️ raw_airports_ourairports already has data, skipping...")
        return
    print("\n📋 Loading OurAirports data...")
    file_path = f"{DATA_RAW}/ourairports.csv"
    df = pd.read_csv(file_path, dtype=str, keep_default_na=False)
    print(f"  Found {len(df):,} airports worldwide")
    conn = pyodbc.connect(conn_str)
    cursor = conn.cursor()
    inserted = 0
    for _, row in df.iterrows():
        # Clean each value with appropriate max lengths
        id_val = clean_value(row.get('id', ''), 50)
        ident_val = clean_value(row.get('ident', ''), 50)
        type_val = clean_value(row.get('type', ''), 100)
        name_val = clean_value(row.get('name', ''), 500)
        latitude_val = clean_value(row.get('latitude_deg', ''), 100)
        longitude_val = clean_value(row.get('longitude_deg', ''), 100)
        elevation_val = clean_value(row.get('elevation_ft', ''), 50)
        continent_val = clean_value(row.get('continent', ''), 10)
        iso_country_val = clean_value(row.get('iso_country', ''), 10)
        iso_region_val = clean_value(row.get('iso_region', ''), 20)
        municipality_val = clean_value(row.get('municipality', ''), 200)
        scheduled_service_val = clean_value(row.get('scheduled_service', ''), 10)
        gps_code_val = clean_value(row.get('gps_code', ''), 20)
        iata_code_val = clean_value(row.get('iata_code', ''), 10)
        local_code_val = clean_value(row.get('local_code', ''), 20)
        home_link_val = clean_value(row.get('home_link', ''), 1000)
        wikipedia_link_val = clean_value(row.get('wikipedia_link', ''), 1000)
        keywords_val = clean_value(row.get('keywords', ''), 500)
        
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
        if inserted % 10000 == 0:
            conn.commit()
            print(f"    Inserted {inserted:,} rows...")
    
    conn.commit()
    cursor.close()
    conn.close()
    print(f"  ✅ Loaded {inserted:,} airports")

def load_monthly_flights():
    if not table_is_empty("raw_flights"):
        print("⚠️ raw_flights already has data, skipping...")
        return
    print("\n✈️ Loading monthly flight data...")
    conn = pyodbc.connect(conn_str)
    cursor = conn.cursor()
    
    columns = [
        'YEAR', 'MONTH', 'DAY', 'DAY_OF_WEEK', 'AIRLINE', 'FLIGHT_NUMBER', 'TAIL_NUMBER',
        'ORIGIN_AIRPORT', 'DESTINATION_AIRPORT', 'SCHEDULED_DEPARTURE', 'DEPARTURE_TIME',
        'DEPARTURE_DELAY', 'TAXI_OUT', 'WHEELS_OFF', 'SCHEDULED_TIME', 'ELAPSED_TIME',
        'AIR_TIME', 'DISTANCE', 'WHEELS_ON', 'TAXI_IN', 'SCHEDULED_ARRIVAL', 'ARRIVAL_TIME',
        'ARRIVAL_DELAY', 'DIVERTED', 'CANCELLED', 'CANCELLATION_REASON', 'AIR_SYSTEM_DELAY',
        'SECURITY_DELAY', 'AIRLINE_DELAY', 'LATE_AIRCRAFT_DELAY', 'WEATHER_DELAY'
    ]
    
    total_inserted = 0
    
    for month in range(1, 13):
        file_path = f"{DATA_MONTHLY}/flights_2015_{month:02d}.csv"
        if not os.path.exists(file_path):
            print(f"  ❌ Month {month}: File not found")
            continue
        
        print(f"  Loading month {month}...")
        df = pd.read_csv(file_path, dtype=str, keep_default_na=False)
        print(f"    Rows in file: {len(df):,}")
        
        inserted = 0
        for _, row in df.iterrows():
            values = []
            for col in columns:
                val = row.get(col, '')
                if val == '' or val == 'NA' or val == 'NaN' or val == 'nan':
                    values.append(None)
                else:
                    values.append(str(val))
            values.append(month)  # load_batch_id
            values.append(datetime.now())  # load_timestamp
            
            cursor.execute("""
                INSERT INTO raw_flights (
                    YEAR, MONTH, DAY, DAY_OF_WEEK, AIRLINE, FLIGHT_NUMBER, TAIL_NUMBER,
                    ORIGIN_AIRPORT, DESTINATION_AIRPORT, SCHEDULED_DEPARTURE, DEPARTURE_TIME,
                    DEPARTURE_DELAY, TAXI_OUT, WHEELS_OFF, SCHEDULED_TIME, ELAPSED_TIME,
                    AIR_TIME, DISTANCE, WHEELS_ON, TAXI_IN, SCHEDULED_ARRIVAL, ARRIVAL_TIME,
                    ARRIVAL_DELAY, DIVERTED, CANCELLED, CANCELLATION_REASON, AIR_SYSTEM_DELAY,
                    SECURITY_DELAY, AIRLINE_DELAY, LATE_AIRCRAFT_DELAY, WEATHER_DELAY,
                    load_batch_id, load_timestamp
                ) VALUES (""" + ",".join(["?"] * 33) + ")", *values)
            inserted += 1
            total_inserted += 1
            
            if inserted % 50000 == 0:
                conn.commit()
                print(f"      Inserted {inserted:,} rows for month {month}...")
        
        conn.commit()
        print(f"  ✅ Month {month}: Loaded {inserted:,} flights")
    
    cursor.close()
    conn.close()
    print(f"\n  ✅ Total flights loaded: {total_inserted:,}")

if __name__ == "__main__":
    print("=" * 60)
    print("LOADING RAW DATA TO MSSQL (CLEAN)")
    print("=" * 60)
    
    load_airlines()
    load_airports_kaggle()
    load_ourairports()
    load_monthly_flights()
    
    print("\n" + "=" * 60)
    print("✅ RAW DATA LOADING COMPLETE!")
    print("=" * 60)