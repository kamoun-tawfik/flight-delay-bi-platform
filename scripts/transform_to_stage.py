import pyodbc
import pandas as pd
import numpy as np

conn_str = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=flight_stage;"
    "UID=sa;"
    "PWD=YourStrong!Password123"
)

raw_conn_str = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=flight_raw;"
    "UID=sa;"
    "PWD=YourStrong!Password123"
)

def clean_int(val):
    """Convert value to int, return 0 if invalid"""
    if val is None or pd.isna(val):
        return 0
    if val == '' or val == 'NA' or val == 'NaN' or val == 'nan':
        return 0
    try:
        return int(float(val))
    except:
        return 0

def clean_str(val, max_len=20):
    """Convert value to string, return None if empty"""
    if val is None or pd.isna(val):
        return None
    if val == '' or val == 'NA' or val == 'NaN' or val == 'nan':
        return None
    s = str(val)
    if len(s) > max_len:
        s = s[:max_len]
    return s

print("=" * 60)
print("TRANSFORMING RAW TO STAGE LAYER")
print("=" * 60)

# Clear existing data
conn = pyodbc.connect(conn_str)
cursor = conn.cursor()
cursor.execute("TRUNCATE TABLE stage_flights")
conn.commit()
print("✅ Cleared stage_flights table")

# Read from RAW
raw_conn = pyodbc.connect(raw_conn_str)
raw_cursor = raw_conn.cursor()

# Get total count
raw_cursor.execute("SELECT COUNT(*) FROM raw_flights")
total = raw_cursor.fetchone()[0]
print(f"Total raw flights: {total:,}")

# Process in batches
batch_size = 50000
offset = 0
total_inserted = 0

while offset < total:
    query = f"""
        SELECT 
            YEAR, MONTH, DAY, DAY_OF_WEEK,
            AIRLINE, FLIGHT_NUMBER, TAIL_NUMBER,
            ORIGIN_AIRPORT, DESTINATION_AIRPORT,
            DEPARTURE_DELAY, ARRIVAL_DELAY,
            CANCELLED, CANCELLATION_REASON,
            AIR_TIME, DISTANCE,
            AIR_SYSTEM_DELAY, SECURITY_DELAY, AIRLINE_DELAY,
            LATE_AIRCRAFT_DELAY, WEATHER_DELAY,
            TAXI_OUT, TAXI_IN,
            load_batch_id
        FROM raw_flights
        ORDER BY raw_id
        OFFSET {offset} ROWS
        FETCH NEXT {batch_size} ROWS ONLY
    """
    
    df = pd.read_sql(query, raw_conn)
    
    if len(df) == 0:
        break
    
    # Create date from YEAR, MONTH, DAY
    df['flight_date'] = pd.to_datetime(df[['YEAR', 'MONTH', 'DAY']], errors='coerce')
    
    # Clean each column
    for _, row in df.iterrows():
        if pd.isna(row['flight_date']):
            continue
        
        try:
            cursor.execute("""
                INSERT INTO stage_flights (
                    flight_date, airline_code, flight_number, origin_code, dest_code,
                    dep_delay_minutes, arr_delay_minutes, is_cancelled, cancellation_reason,
                    air_time_minutes, distance_miles, carrier_delay_minutes, weather_delay_minutes,
                    nas_delay_minutes, security_delay_minutes, late_aircraft_delay_minutes,
                    tail_number, taxi_out_minutes, taxi_in_minutes, 
                    year, month, day, day_of_week, load_batch_id
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
                row['flight_date'],
                clean_str(row['AIRLINE'], 5),
                clean_str(row['FLIGHT_NUMBER'], 10),
                clean_str(row['ORIGIN_AIRPORT'], 5),
                clean_str(row['DESTINATION_AIRPORT'], 5),
                clean_int(row['DEPARTURE_DELAY']),
                clean_int(row['ARRIVAL_DELAY']),
                1 if str(row['CANCELLED']) == '1' else 0,
                clean_str(row['CANCELLATION_REASON'], 2),
                clean_int(row['AIR_TIME']),
                clean_int(row['DISTANCE']),
                clean_int(row['AIRLINE_DELAY']),
                clean_int(row['WEATHER_DELAY']),
                clean_int(row['AIR_SYSTEM_DELAY']),
                clean_int(row['SECURITY_DELAY']),
                clean_int(row['LATE_AIRCRAFT_DELAY']),
                clean_str(row['TAIL_NUMBER'], 20),
                clean_int(row['TAXI_OUT']),
                clean_int(row['TAXI_IN']),
                clean_int(row['YEAR']),
                clean_int(row['MONTH']),
                clean_int(row['DAY']),
                clean_int(row['DAY_OF_WEEK']),
                clean_int(row['load_batch_id'])
            )
            total_inserted += 1
            
        except Exception as e:
            continue
    
    conn.commit()
    offset += batch_size
    print(f"  Processed {min(offset, total):,} / {total:,} rows (inserted: {total_inserted:,})")

# Verify
cursor.execute("SELECT COUNT(*) FROM stage_flights")
count = cursor.fetchone()[0]
print(f"\n✅ stage_flights loaded with {count:,} rows")

cursor.close()
conn.close()
raw_conn.close()