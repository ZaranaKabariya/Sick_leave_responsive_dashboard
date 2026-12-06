SHOW TABLES;
SELECT * FROM raw_unemloyement;


-- Clean unemployment dataset
-- Keep original raw table unchanged

CREATE OR REPLACE TABLE cleaned_unemployment AS

SELECT
    -- Dataset information
    'unemployment_data' AS dataset_name,

    -- Country information
    TRIM(geo) AS country_code,
    TRIM("Geopolitical entity (reporting)") AS country_name,

    -- Frequency
    TRIM(freq) AS frequency_code,
    TRIM("Time frequency") AS frequency,

    -- Seasonal adjustment
    TRIM(s_adj) AS sa_code,
    TRIM("Seasonal adjustment") AS seasonal_adjustment,

    -- Age
    TRIM(age) AS age,
    TRIM("Age class") AS age_group,

    -- Units
    TRIM(unit) AS unit_code,
    TRIM("Unit of measure") AS unit_of_measure,

    -- Sex
    TRIM(sex) AS sex,
    TRIM("Sex") AS sex_type,

    -- Time
    TRIM(TIME_PERIOD) AS time_period,
    TRY_CAST(LEFT(TIME_PERIOD, 4) AS INTEGER) AS year,
    TRY_CAST(RIGHT(TIME_PERIOD, 2) AS INTEGER) AS month,

    -- Unemployment observation
    TRY_CAST(OBS_VALUE AS DOUBLE) AS unemployment_value,


FROM raw_unemloyement

WHERE TRY_CAST(OBS_VALUE AS DOUBLE) IS NOT NULL
  AND TRY_CAST(TIME_PERIOD || '-01' AS DATE) IS NOT NULL;

-- Inspect cleaned table
SELECT *
FROM cleaned_unemployment
ORDER BY country_code, year, month;

SELECT * from cleaned_unemployment WHERE country_name= 'Denmark';