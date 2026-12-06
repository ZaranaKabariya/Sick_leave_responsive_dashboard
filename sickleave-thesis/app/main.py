from pathlib import Path
import duckdb
import streamlit as st
import plotly.express as px

st.set_page_config(
    page_title="Sick Leave Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("OECD Sick Leave Analysis")

st.caption(
    "Interactive analysis of annual sick leave "
    "across European countries."
)

# Connect to existing database
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "processed" / "thesis.duckdb"

@st.cache_data
def load_data():
    with duckdb.connect(str(DB_PATH), read_only=True) as conn:
        return conn.execute("""
            SELECT
                country_code,
                country_name,
                year,
                sick_leave_value
            FROM cleaned_sick_leave
            ORDER BY country_name, year
        """).df()


df = load_data()

# Sidebar filters
st.sidebar.header("Filters")

countries = sorted(df["country_name"].unique())

selected_countries = st.sidebar.multiselect(
    "Select countries",
    countries,
    default=["Germany", "Sweden"]
)

year_range = st.sidebar.slider(
    "Year range",
    min_value=int(df["year"].min()),
    max_value=int(df["year"].max()),
    value=(2003, 2024)
)

filtered = df[
    df["country_name"].isin(selected_countries)
    & df["year"].between(*year_range)
]

# Metrics
col1, col2, col3 = st.columns(3)

col1.metric("Countries", filtered["country_name"].nunique())
col2.metric("Observations", filtered["sick_leave_value"].count())
col3.metric("Missing values", filtered["sick_leave_value"].isna().sum())

# Line chart
st.subheader("Sick Leave Over Time")

fig = px.line(
    filtered.sort_values(["country_name", "year"]),
    x="year",
    y="sick_leave_value",
    color="country_name",
    markers=True,
    labels={
        "year": "Year",
        "sick_leave_value": "Sick leave (weeks)",
        "country_name": "Country"
    }
)

fig.update_traces(connectgaps=False)

st.plotly_chart(fig, use_container_width=True)

# Data table
st.subheader("Data Table")

st.dataframe(filtered, use_container_width=True, hide_index=True)

st.caption(
    "Source: https://data-explorer.oecd.org/"
)
