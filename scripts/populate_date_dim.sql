USE flight_dwh;
GO

-- Populate date dimension for 2015
DECLARE @StartDate DATE = '2015-01-01'
DECLARE @EndDate DATE = '2015-12-31'

PRINT 'Populating dim_date table for 2015...'

WHILE @StartDate <= @EndDate
BEGIN
    INSERT INTO dim_date (
        date_sk,
        full_date,
        year,
        quarter,
        month,
        month_name,
        day,
        day_of_week,
        day_name,
        is_weekend
    )
    VALUES (
        -- date_sk: integer key like 20150101
        CAST(CONVERT(VARCHAR(8), @StartDate, 112) AS INT),
        
        -- full_date: actual date
        @StartDate,
        
        -- year
        YEAR(@StartDate),
        
        -- quarter (1-4)
        DATEPART(QUARTER, @StartDate),
        
        -- month (1-12)
        MONTH(@StartDate),
        
        -- month name (January, February, etc.)
        DATENAME(MONTH, @StartDate),
        
        -- day of month (1-31)
        DAY(@StartDate),
        
        -- day of week (1-7, where 1 = Sunday in SQL Server)
        DATEPART(WEEKDAY, @StartDate),
        
        -- day name (Sunday, Monday, etc.)
        DATENAME(WEEKDAY, @StartDate),
        
        -- is_weekend (1 = Saturday or Sunday, 0 = weekday)
        CASE WHEN DATEPART(WEEKDAY, @StartDate) IN (1, 7) THEN 1 ELSE 0 END
    )
    
    SET @StartDate = DATEADD(DAY, 1, @StartDate)
END

PRINT '✅ dim_date population complete!'

-- Show verification
PRINT ''
PRINT 'Verification Results:'
PRINT '====================='

-- Count rows
DECLARE @rowCount INT
SELECT @rowCount = COUNT(*) FROM dim_date
PRINT 'Total rows in dim_date: ' + CAST(@rowCount AS VARCHAR(10))

-- Show first 5 rows
PRINT ''
PRINT 'First 5 rows:'
SELECT TOP 5 
    date_sk,
    full_date,
    year,
    month,
    month_name,
    day,
    day_name,
    is_weekend
FROM dim_date 
ORDER BY full_date

-- Show last 5 rows
PRINT ''
PRINT 'Last 5 rows:'
SELECT TOP 5 
    date_sk,
    full_date,
    year,
    month,
    month_name,
    day,
    day_name,
    is_weekend
FROM dim_date 
ORDER BY full_date DESC

-- Show weekend vs weekday counts
PRINT ''
PRINT 'Weekend vs Weekday Distribution:'
SELECT 
    CASE WHEN is_weekend = 1 THEN 'Weekend' ELSE 'Weekday' END AS day_type,
    COUNT(*) AS days_count
FROM dim_date
GROUP BY is_weekend
GO