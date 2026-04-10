import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

# -------------------------
# PAGE SETUP
# -------------------------
st.set_page_config(page_title="HousingPulse Dashboard", layout="wide")

st.title("HousingPulse Dashboard")
st.write("Analyze the relationship between rent and housing prices across U.S. states.")

# -------------------------
# LOAD DATA
# -------------------------
@st.cache_data
def load_data():
    hud = pd.read_excel("FY26_FMRs.xlsx")
    hpi = pd.read_excel("hpi_po_state.xlsx")
    return hud, hpi

hud, hpi = load_data()

# -------------------------
# DEBUG: RAW DATA CHECK
# -------------------------
st.subheader("Debug: Raw Dataset Check")

st.write("HUD columns:")
st.write(hud.columns.tolist())

st.write("HPI columns:")
st.write(hpi.columns.tolist())

st.write("HUD first 5 rows:")
st.dataframe(hud.head())

st.write("HPI first 5 rows:")
st.dataframe(hpi.head())

# -------------------------
# CLEAN COLUMN NAMES
# -------------------------
hud.columns = hud.columns.str.strip()
hpi.columns = hpi.columns.str.strip()

# -------------------------
# CHECK REQUIRED COLUMNS
# -------------------------
required_hud_cols = ["state", "fmr_2"]
required_hpi_cols = ["state", "index_nsa"]

missing_hud = [col for col in required_hud_cols if col not in hud.columns]
missing_hpi = [col for col in required_hpi_cols if col not in hpi.columns]

if missing_hud:
    st.error(f"HUD dataset is missing these required columns: {missing_hud}")

if missing_hpi:
    st.error(f"HPI dataset is missing these required columns: {missing_hpi}")

if missing_hud or missing_hpi:
    st.stop()

# -------------------------
# CLEAN STATE COLUMNS
# -------------------------
hud["state"] = hud["state"].astype(str).str.strip().str.upper()
hpi["state"] = hpi["state"].astype(str).str.strip().str.upper()

# Optional mapping in case HPI uses full state names
state_to_abbrev = {
    "ALABAMA": "AL",
    "ALASKA": "AK",
    "ARIZONA": "AZ",
    "ARKANSAS": "AR",
    "CALIFORNIA": "CA",
    "COLORADO": "CO",
    "CONNECTICUT": "CT",
    "DELAWARE": "DE",
    "FLORIDA": "FL",
    "GEORGIA": "GA",
    "HAWAII": "HI",
    "IDAHO": "ID",
    "ILLINOIS": "IL",
    "INDIANA": "IN",
    "IOWA": "IA",
    "KANSAS": "KS",
    "KENTUCKY": "KY",
    "LOUISIANA": "LA",
    "MAINE": "ME",
    "MARYLAND": "MD",
    "MASSACHUSETTS": "MA",
    "MICHIGAN": "MI",
    "MINNESOTA": "MN",
    "MISSISSIPPI": "MS",
    "MISSOURI": "MO",
    "MONTANA": "MT",
    "NEBRASKA": "NE",
    "NEVADA": "NV",
    "NEW HAMPSHIRE": "NH",
    "NEW JERSEY": "NJ",
    "NEW MEXICO": "NM",
    "NEW YORK": "NY",
    "NORTH CAROLINA": "NC",
    "NORTH DAKOTA": "ND",
    "OHIO": "OH",
    "OKLAHOMA": "OK",
    "OREGON": "OR",
    "PENNSYLVANIA": "PA",
    "RHODE ISLAND": "RI",
    "SOUTH CAROLINA": "SC",
    "SOUTH DAKOTA": "SD",
    "TENNESSEE": "TN",
    "TEXAS": "TX",
    "UTAH": "UT",
    "VERMONT": "VT",
    "VIRGINIA": "VA",
    "WASHINGTON": "WA",
    "WEST VIRGINIA": "WV",
    "WISCONSIN": "WI",
    "WYOMING": "WY",
    "DISTRICT OF COLUMBIA": "DC"
}

hpi["state"] = hpi["state"].replace(state_to_abbrev)

# -------------------------
# CONVERT NUMERIC COLUMNS
# -------------------------
hud["fmr_2"] = pd.to_numeric(hud["fmr_2"], errors="coerce")
hpi["index_nsa"] = pd.to_numeric(hpi["index_nsa"], errors="coerce")

# -------------------------
# DEBUG: CLEANED DATA CHECK
# -------------------------
st.subheader("Debug: Cleaned Data Check")

st.write("HUD state sample:")
st.write(hud["state"].dropna().unique()[:20])

st.write("HPI state sample:")
st.write(hpi["state"].dropna().unique()[:20])

st.write("HUD non-null fmr_2 count:")
st.write(hud["fmr_2"].notna().sum())

st.write("HPI non-null index_nsa count:")
st.write(hpi["index_nsa"].notna().sum())

# -------------------------
# GROUP DATA
# -------------------------
hud_grouped = hud.groupby("state", as_index=False)["fmr_2"].mean()
hud_grouped.rename(columns={"fmr_2": "avg_rent_2br"}, inplace=True)

hpi_grouped = hpi.groupby("state", as_index=False)["index_nsa"].mean()
hpi_grouped.rename(columns={"index_nsa": "avg_hpi"}, inplace=True)

# -------------------------
# DEBUG: GROUPED DATA CHECK
# -------------------------
st.subheader("Debug: Grouped Data Check")

st.write("HUD grouped rows:")
st.write(len(hud_grouped))

st.write("HPI grouped rows:")
st.write(len(hpi_grouped))

st.write("HUD grouped preview:")
st.dataframe(hud_grouped.head(10))

st.write("HPI grouped preview:")
st.dataframe(hpi_grouped.head(10))

# -------------------------
# MERGE DATA
# -------------------------
merged = pd.merge(hud_grouped, hpi_grouped, on="state", how="inner")

# -------------------------
# DEBUG: MERGED DATA CHECK
# -------------------------
st.subheader("Debug: Merge Check")

st.write("Merged rows:")
st.write(len(merged))

st.write("Merged preview:")
st.dataframe(merged.head(20))

if merged.empty:
    st.error("The merged dataset is empty. The state values in the two files do not match, or one of the files does not contain usable data in the expected columns.")
    st.stop()

# -------------------------
# SIDEBAR FILTER
# -------------------------
st.sidebar.header("Filters")

selected_states = st.sidebar.multiselect(
    "Select States",
    options=sorted(merged["state"].unique()),
    default=sorted(merged["state"].unique())
)

filtered = merged[merged["state"].isin(selected_states)]

# -------------------------
# METRICS
# -------------------------
st.subheader("Summary Metrics")
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total States", len(filtered))

with col2:
    st.metric("Average 2BR Rent", round(filtered["avg_rent_2br"].mean(), 2))

with col3:
    st.metric("Average HPI", round(filtered["avg_hpi"].mean(), 2))

# -------------------------
# DATA PREVIEW
# -------------------------
st.subheader("Data Preview")
st.dataframe(filtered)

# -------------------------
# SCATTER PLOT
# -------------------------
st.subheader("Rent vs Housing Price Index")

fig, ax = plt.subplots(figsize=(10, 6))
ax.scatter(filtered["avg_hpi"], filtered["avg_rent_2br"])

for i, txt in enumerate(filtered["state"]):
    ax.text(
        filtered["avg_hpi"].iloc[i],
        filtered["avg_rent_2br"].iloc[i],
        txt,
        fontsize=8
    )

ax.set_xlabel("Average Housing Price Index")
ax.set_ylabel("Average 2BR Rent")
ax.set_title("Housing Price vs Rent by State")

st.pyplot(fig)

# -------------------------
# INSIGHTS
# -------------------------
st.subheader("Insights")
st.write("""
This dashboard compares average 2-bedroom rent and average housing price index by state.
The current Milestone 2 version demonstrates:
- external data integration,
- data cleaning and transformation,
- dataset merging,
- visualization in a GUI dashboard.
""")

# -------------------------
# FUTURE DEVELOPMENT
# -------------------------
st.subheader("Future Development")
st.write("""
Planned next steps:
- add time-series charts,
- allow regional filtering,
- add user login,
- connect to a cloud database,
- support saved alerts and notification features.
""")
