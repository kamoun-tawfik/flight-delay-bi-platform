-- Create RAW database
CREATE DATABASE flight_raw;
GO

-- Create STAGE database  
CREATE DATABASE flight_stage;
GO

-- Create DWH database
CREATE DATABASE flight_dwh;
GO

USE flight_raw;
GO

-- Raw flights table 
CREATE TABLE raw_flights (
    raw_id INT IDENTITY(1,1) PRIMARY KEY,
    YEAR VARCHAR(4),
    MONTH VARCHAR(2),
    DAY VARCHAR(2),
    DAY_OF_WEEK VARCHAR(2),
    AIRLINE VARCHAR(10),
    FLIGHT_NUMBER VARCHAR(10),
    TAIL_NUMBER VARCHAR(20),
    ORIGIN_AIRPORT VARCHAR(5),
    DESTINATION_AIRPORT VARCHAR(5),
    SCHEDULED_DEPARTURE VARCHAR(10),
    DEPARTURE_TIME VARCHAR(10),
    DEPARTURE_DELAY VARCHAR(10),
    TAXI_OUT VARCHAR(10),
    WHEELS_OFF VARCHAR(10),
    SCHEDULED_TIME VARCHAR(10),
    ELAPSED_TIME VARCHAR(10),
    AIR_TIME VARCHAR(10),
    DISTANCE VARCHAR(10),
    WHEELS_ON VARCHAR(10),
    TAXI_IN VARCHAR(10),
    SCHEDULED_ARRIVAL VARCHAR(10),
    ARRIVAL_TIME VARCHAR(10),
    ARRIVAL_DELAY VARCHAR(10),
    DIVERTED VARCHAR(5),
    CANCELLED VARCHAR(5),
    CANCELLATION_REASON VARCHAR(2),
    AIR_SYSTEM_DELAY VARCHAR(10),
    SECURITY_DELAY VARCHAR(10),
    AIRLINE_DELAY VARCHAR(10),
    LATE_AIRCRAFT_DELAY VARCHAR(10),
    WEATHER_DELAY VARCHAR(10),
    load_batch_id INT,
    load_timestamp DATETIME DEFAULT GETDATE()
);

-- Raw airlines (from Kaggle airlines.csv)
CREATE TABLE raw_airlines (
    airline_id INT IDENTITY(1,1) PRIMARY KEY,
    IATA_CODE VARCHAR(5),
    AIRLINE VARCHAR(100),
    load_timestamp DATETIME DEFAULT GETDATE()
);

-- Raw airports - KAGGLE source
CREATE TABLE raw_airports_kaggle (
    airport_id INT IDENTITY(1,1) PRIMARY KEY,
    IATA_CODE VARCHAR(5),
    AIRPORT VARCHAR(200),
    CITY VARCHAR(100),
    STATE VARCHAR(2),
    COUNTRY VARCHAR(50),
    LATITUDE VARCHAR(20),
    LONGITUDE VARCHAR(20),
    load_timestamp DATETIME DEFAULT GETDATE()
);

-- Raw airports - OURAIRPORTS source
CREATE TABLE raw_airports_ourairports (
    airport_id INT IDENTITY(1,1) PRIMARY KEY,
    id VARCHAR(20),
    ident VARCHAR(20),
    type VARCHAR(50),
    name VARCHAR(200),
    latitude_deg VARCHAR(20),
    longitude_deg VARCHAR(20),
    elevation_ft VARCHAR(20),
    continent VARCHAR(5),
    iso_country VARCHAR(5),
    iso_region VARCHAR(10),
    municipality VARCHAR(100),
    scheduled_service VARCHAR(5),
    gps_code VARCHAR(10),
    iata_code VARCHAR(5),
    local_code VARCHAR(10),
    home_link VARCHAR(500),
    wikipedia_link VARCHAR(500),
    keywords VARCHAR(500),
    load_timestamp DATETIME DEFAULT GETDATE()
);
GO