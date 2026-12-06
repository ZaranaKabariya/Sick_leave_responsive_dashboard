-- create new table
CREATE OR REPLACE TABLE cleaned_sick_leave AS
SELECT
    -- dataset information
    CASE LOWER(TRIM(STRUCTURE_NAME))
        WHEN 'sick leave from work' THEN 'sick_leave_from_work'
    END AS dataset_name,
    -- country information
    CASE TRIM(REF_AREA)
        WHEN 'AUT' THEN 'AT'
        WHEN 'DNK' THEN 'DK'
        WHEN 'DEU' THEN 'DE'
        WHEN 'ITA' THEN 'IT'
        WHEN 'NLD' THEN 'NL'
        WHEN 'POL' THEN 'PL'
        WHEN 'ESP' THEN 'ES'
        WHEN 'SWE' THEN 'SE'
        ELSE NULL
    END AS country_code,

    TRIM("Reference area") AS country_name,
    -- Time
    FREQ AS frequency_code,
    "Frequency of observation" AS frequency,
    TRY_CAST(TIME_PERIOD AS INTEGER) AS year,
    -- Sick levae measurement
    TRY_CAST(OBS_VALUE AS DOUBLE) AS sick_leave_value,
    -- Units
    UNIT_MEASURE AS unit_code,
    CASE LOWER(TRIM( "Unit of measure"))
        WHEN 'weeks per year per person' THEN 'weeks_per_year_per_person'
    END AS unit_name
FROM raw_sick_leave;

SELECT * FROM cleaned_sick_leave;
SELECT * FROM cleaned_sick_leave ORDER BY country_code, year;

-- Insert Germany 2020 as a missing observation

INSERT INTO cleaned_sick_leave(
    dataset_name,
    country_code,
    country_name,
    frequency_code,
    frequency,
    year,
    sick_leave_value,
    unit_code,
    unit_name
)

SELECT
    dataset_name,
    country_code,
    country_name,
    frequency_code,
    frequency,
    2020 AS year,
    NULL :: DOUBLE AS sick_leave_value,
    unit_code,
    unit_name
FROM cleaned_sick_leave AS s

WHERE s.country_code = 'DE'
  AND s.year = 2019

  -- Prevent duplicate Germany 2020 records
  AND NOT EXISTS (
      SELECT 1
      FROM cleaned_sick_leave AS existing
      WHERE existing.country_code = 'DE'
        AND existing.year = 2020
  )
  ORDER BY country_code, year;