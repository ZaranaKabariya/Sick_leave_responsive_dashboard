# Sick Leave and the Economy — thesis starter

## Run
Install Docker Desktop, open a terminal in this directory, then run:

```bash
docker compose up --build
```

Open http://localhost:8501 . The container runs the cleaning pipeline before starting Streamlit. Stop with Ctrl+C.

## Files
- `data/raw/oecd_sick_leave.csv`: original uploaded OECD data, preserved
- `pipeline/prepare.py`: validates and cleans observations, writes Parquet and DuckDB
- `data/processed/thesis.duckdb`: generated analytical database
- `app/main.py`: interactive Streamlit dashboard
- `data/raw/economic_indicators.example.csv`: schema example, NOT real indicator data

## Add other indicators
Create `data/raw/economic_indicators.csv` with columns:
`country_code,year,indicator,value,unit,source`

Use ISO alpha-3 codes (DEU, SWE, etc.) and annual years. Each row must be a unique `(country_code, year, indicator)` combination; choose one harmonized unit and methodology for each indicator. The example contains a placeholder 0 and MUST NOT be used as actual economic data.

Run `docker compose up --build` again after adding the file. The pipeline creates a `country_year_analysis` DuckDB view joining observations by country and year, while retaining unmatched sick-leave rows. Streamlit compares matched observations only.

## Data cautions
- Original data has 175 records for eight countries, 2003–2024. Not all country-year combinations are present.
- Sick leave is `WKAB` measured in `WK_Y_PS` (weeks/year/person); do not mix with days or percentages without conversion and documentation.
- No imputation of missing country-years; preserve missingness and report coverage.
- Cross-country differences may reflect definitions, institutions and reporting methods.
- This starter shows exploration; storytelling, uncertainty visualization, provenance tables and evaluation remain future thesis tasks.
