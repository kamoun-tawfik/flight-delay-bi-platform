import pandas as pd
import pyodbc
from elasticsearch import Elasticsearch, helpers
import warnings
import time
warnings.filterwarnings('ignore')

print("=" * 60)
print("LOADING 500K FLIGHT SAMPLE TO ELASTICSEARCH")
print("=" * 60)

# Wait for Elasticsearch to be ready
print("\n🔍 Waiting for Elasticsearch to be ready...")
max_retries = 10
for i in range(max_retries):
    try:
        es = Elasticsearch(['http://localhost:9200'], request_timeout=30)
        if es.ping():
            print(f"  ✅ Connected to Elasticsearch (attempt {i+1})")
            break
    except Exception as e:
        print(f"  ⏳ Waiting... (attempt {i+1}/{max_retries})")
        time.sleep(5)
else:
    print("  ❌ Could not connect to Elasticsearch. Make sure Docker is running.")
    print("  Run: docker-compose up -d")
    exit(1)

# Delete existing index if it exists
if es.indices.exists(index='flight_events'):
    es.indices.delete(index='flight_events')
    print("  ✅ Deleted existing flight_events index")

# Create index with geo_point mapping
mapping = {
    "mappings": {
        "properties": {
            "origin_location": {"type": "geo_point"},
            "dest_location": {"type": "geo_point"},
            "dep_delay": {"type": "integer"},
            "arr_delay": {"type": "integer"},
            "airline": {"type": "keyword"},
            "origin": {"type": "keyword"},
            "dest": {"type": "keyword"},
            "flight_date": {"type": "date"},
            "carrier_delay": {"type": "integer"},
            "weather_delay": {"type": "integer"},
            "nas_delay": {"type": "integer"},
            "security_delay": {"type": "integer"},
            "late_aircraft_delay": {"type": "integer"},
            "distance": {"type": "integer"}
        }
    }
}

es.indices.create(index='flight_events', body=mapping)
print("  ✅ Created flight_events index with geo_point mapping")

# Load airport coordinates from OurAirports
print("\n📋 Loading airport coordinates...")
airports_df = pd.read_csv('D:/flight_bi_project/data/raw/ourairports.csv')
airport_coords = {}
for _, row in airports_df.iterrows():
    if pd.notna(row.get('iata_code')) and pd.notna(row.get('latitude_deg')):
        airport_coords[row['iata_code']] = {
            'lat': float(row['latitude_deg']),
            'lon': float(row['longitude_deg'])
        }
print(f"  Loaded {len(airport_coords)} airport coordinates")

# Load 500K sample flight data from STAGE
print("\n✈️ Loading 500,000 flight samples from MSSQL...")
conn_str = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=flight_stage;"
    "UID=sa;"
    "PWD=YourStrong!Password123"
)

conn = pyodbc.connect(conn_str)

# Get total count for reference
cursor = conn.cursor()
cursor.execute("SELECT COUNT(*) FROM stage_flights WHERE flight_date IS NOT NULL AND origin_code IS NOT NULL AND dest_code IS NOT NULL")
total_count = cursor.fetchone()[0]
print(f"  Total available flights: {total_count:,}")

# Load 500,000 sample
sample_size = 500000
query = f"""
    SELECT TOP {sample_size}
        flight_date,
        airline_code,
        origin_code,
        dest_code,
        dep_delay_minutes,
        arr_delay_minutes,
        carrier_delay_minutes,
        weather_delay_minutes,
        nas_delay_minutes,
        security_delay_minutes,
        late_aircraft_delay_minutes,
        distance_miles
    FROM stage_flights
    WHERE flight_date IS NOT NULL
      AND origin_code IS NOT NULL
      AND dest_code IS NOT NULL
    ORDER BY flight_date
"""

df = pd.read_sql(query, conn)
print(f"  Loaded {len(df):,} real flight records from your data")

# Show date range
min_date = df['flight_date'].min()
max_date = df['flight_date'].max()
print(f"  Date range: {min_date} to {max_date}")

# Prepare for Elasticsearch
print("\n📤 Loading data to Elasticsearch...")
actions = []
for _, row in df.iterrows():
    origin_coord = airport_coords.get(row['origin_code'], {'lat': 0, 'lon': 0})
    
    action = {
        "_index": "flight_events",
        "_source": {
            "flight_date": row['flight_date'].strftime('%Y-%m-%d'),
            "airline": str(row['airline_code']),
            "origin": str(row['origin_code']),
            "dest": str(row['dest_code']),
            "dep_delay": int(row['dep_delay_minutes']) if pd.notna(row['dep_delay_minutes']) else 0,
            "arr_delay": int(row['arr_delay_minutes']) if pd.notna(row['arr_delay_minutes']) else 0,
            "origin_location": {"lat": origin_coord['lat'], "lon": origin_coord['lon']},
            "carrier_delay": int(row['carrier_delay_minutes']) if pd.notna(row['carrier_delay_minutes']) else 0,
            "weather_delay": int(row['weather_delay_minutes']) if pd.notna(row['weather_delay_minutes']) else 0,
            "nas_delay": int(row['nas_delay_minutes']) if pd.notna(row['nas_delay_minutes']) else 0,
            "security_delay": int(row['security_delay_minutes']) if pd.notna(row['security_delay_minutes']) else 0,
            "late_aircraft_delay": int(row['late_aircraft_delay_minutes']) if pd.notna(row['late_aircraft_delay_minutes']) else 0,
            "distance": int(row['distance_miles']) if pd.notna(row['distance_miles']) else 0
        }
    }
    actions.append(action)

# Bulk load
success, failed = helpers.bulk(es, actions, stats_only=True, raise_on_error=False)
print(f"  ✅ Loaded: {success:,} records")
if failed > 0:
    print(f"  ⚠️ Failed: {failed} records")

conn.close()

# Verify
count = es.count(index='flight_events')
print(f"\n📊 Total records in Elasticsearch: {count['count']:,}")

print("\n" + "=" * 60)
print("ELASTICSEARCH LOADING COMPLETE!")
print("=" * 60)
print("\n🌐 Next: Open Kibana at http://localhost:5601")