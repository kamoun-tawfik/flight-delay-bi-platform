import pyodbc

dwh_conn_str = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=flight_dwh;"
    "UID=sa;"
    "PWD=YourStrong!Password123"
)

stage_conn_str = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=flight_stage;"
    "UID=sa;"
    "PWD=YourStrong!Password123"
)

print("=" * 60)
print("LOADING DWH (STAR SCHEMA)")
print("=" * 60)

# Connect to DWH
dwh_conn = pyodbc.connect(dwh_conn_str)
dwh_cursor = dwh_conn.cursor()

# Connect to STAGE
stage_conn = pyodbc.connect(stage_conn_str)
stage_cursor = stage_conn.cursor()

# Clear existing data from DWH tables
print("\n📊 Clearing existing DWH tables...")
dwh_cursor.execute("TRUNCATE TABLE fact_daily_summary")
dwh_cursor.execute("DELETE FROM dim_airline")
dwh_cursor.execute("DELETE FROM dim_airport")
dwh_conn.commit()
print("  ✅ Cleared existing DWH tables")

# =============================================
# Load dim_airline
# =============================================
print("\n📊 Loading dim_airline...")

stage_cursor.execute("""
    SELECT DISTINCT airline_code 
    FROM stage_flights 
    WHERE airline_code IS NOT NULL AND airline_code != ''
""")

airlines = stage_cursor.fetchall()
print(f"  Found {len(airlines)} unique airlines")

for row in airlines:
    airline_code = row[0]
    dwh_cursor.execute("""
        IF NOT EXISTS (SELECT 1 FROM dim_airline WHERE airline_code = ?)
        INSERT INTO dim_airline (airline_code, airline_name) VALUES (?, ?)
    """, airline_code, airline_code, airline_code)

dwh_conn.commit()

dwh_cursor.execute("SELECT COUNT(*) FROM dim_airline")
airline_count = dwh_cursor.fetchone()[0]
print(f"  ✅ dim_airline: {airline_count} rows")

# =============================================
# Load dim_airport
# =============================================
print("\n📊 Loading dim_airport...")

stage_cursor.execute("""
    SELECT DISTINCT origin_code 
    FROM stage_flights 
    WHERE origin_code IS NOT NULL AND origin_code != ''
    UNION
    SELECT DISTINCT dest_code 
    FROM stage_flights 
    WHERE dest_code IS NOT NULL AND dest_code != ''
""")

airports = stage_cursor.fetchall()
print(f"  Found {len(airports)} unique airports")

for row in airports:
    airport_code = row[0]
    dwh_cursor.execute("""
        IF NOT EXISTS (SELECT 1 FROM dim_airport WHERE iata_code = ?)
        INSERT INTO dim_airport (iata_code, airport_name, city, state, country, latitude, longitude)
        VALUES (?, ?, NULL, NULL, NULL, NULL, NULL)
    """, airport_code, airport_code, airport_code)

dwh_conn.commit()

dwh_cursor.execute("SELECT COUNT(*) FROM dim_airport")
airport_count = dwh_cursor.fetchone()[0]
print(f"  ✅ dim_airport: {airport_count} rows")

# =============================================
# Load fact_daily_summary (FIXED)
# =============================================
print("\n📊 Loading fact_daily_summary (this will take 5-10 minutes)...")

# Fixed: Convert BIT to INT using CAST
fact_query = """
    INSERT INTO fact_daily_summary (
        date_sk, airline_sk, origin_sk, dest_sk,
        total_flights, delayed_flights, cancelled_flights,
        avg_dep_delay_minutes, avg_arr_delay_minutes,
        total_carrier_delay_minutes, total_weather_delay_minutes,
        total_nas_delay_minutes, total_security_delay_minutes,
        total_late_aircraft_delay_minutes
    )
    SELECT 
        d.date_sk,
        da.airline_sk,
        o.airport_sk as origin_sk,
        dest.airport_sk as dest_sk,
        COUNT(*) as total_flights,
        SUM(CASE WHEN s.dep_delay_minutes > 15 THEN 1 ELSE 0 END) as delayed_flights,
        SUM(CAST(s.is_cancelled AS INT)) as cancelled_flights,
        AVG(CAST(s.dep_delay_minutes AS FLOAT)) as avg_dep_delay_minutes,
        AVG(CAST(s.arr_delay_minutes AS FLOAT)) as avg_arr_delay_minutes,
        SUM(s.carrier_delay_minutes) as total_carrier_delay_minutes,
        SUM(s.weather_delay_minutes) as total_weather_delay_minutes,
        SUM(s.nas_delay_minutes) as total_nas_delay_minutes,
        SUM(s.security_delay_minutes) as total_security_delay_minutes,
        SUM(s.late_aircraft_delay_minutes) as total_late_aircraft_delay_minutes
    FROM flight_stage.dbo.stage_flights s
    JOIN flight_dwh.dbo.dim_date d ON d.full_date = s.flight_date
    JOIN flight_dwh.dbo.dim_airline da ON da.airline_code = s.airline_code
    JOIN flight_dwh.dbo.dim_airport o ON o.iata_code = s.origin_code
    JOIN flight_dwh.dbo.dim_airport dest ON dest.iata_code = s.dest_code
    WHERE s.flight_date IS NOT NULL
    GROUP BY d.date_sk, da.airline_sk, o.airport_sk, dest.airport_sk
"""

dwh_cursor.execute(fact_query)
dwh_conn.commit()

dwh_cursor.execute("SELECT COUNT(*) FROM fact_daily_summary")
fact_count = dwh_cursor.fetchone()[0]
print(f"  ✅ fact_daily_summary: {fact_count:,} rows")

# =============================================
# Final Summary
# =============================================
print("\n" + "=" * 60)
print("FINAL VERIFICATION")
print("=" * 60)

dwh_cursor.execute("""
    SELECT 'dim_date' AS table_name, COUNT(*) AS row_count FROM dim_date
    UNION ALL
    SELECT 'dim_airline', COUNT(*) FROM dim_airline
    UNION ALL
    SELECT 'dim_airport', COUNT(*) FROM dim_airport
    UNION ALL
    SELECT 'fact_daily_summary', COUNT(*) FROM fact_daily_summary
""")

for row in dwh_cursor.fetchall():
    print(f"  {row[0]}: {row[1]:,} rows")

# Clean up
dwh_cursor.close()
dwh_conn.close()
stage_cursor.close()
stage_conn.close()

print("\n" + "=" * 60)
print("✅ DWH LOADING COMPLETE!")
print("=" * 60)