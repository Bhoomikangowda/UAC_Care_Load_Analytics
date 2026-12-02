import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Unaccompanied Children Care Analytics",
    layout="wide"
)


# --------------------------------------------------
# 2. LOAD DATASET
# --------------------------------------------------

@st.cache_data
def load_data():

    data = pd.read_excel("excel.xlsx")

    data["Date"] = pd.to_datetime(data["Date"])

    data = data.sort_values("Date").reset_index(drop=True)

    # Calculate total children under care
    data["Total Children Under Care"] = (
        data["Children in CBP custody"] +
        data["Children in HHS Care"]
    )

    # Calculate net intake pressure
    data["Net Intake Pressure"] = (
        data["Children apprehended and placed in CBP custody*"] -
        data["Children discharged from HHS Care"]
    )

    # Calculate discharge offset ratio
    data["Discharge Offset Ratio"] = (
        data["Children discharged from HHS Care"] /
        data["Children apprehended and placed in CBP custody*"].replace(
            0, np.nan
        )
    ) * 100

    return data


try:
    df = load_data()

except FileNotFoundError:
    st.error(
        "Dataset not found. Please place excel.xlsx "
        "in the same folder as app.py."
    )
    st.stop()


# --------------------------------------------------
# 3. DASHBOARD TITLE
# --------------------------------------------------

st.title("System Capacity & Care Load Analytics")

st.subheader(
    "Analysis of Unaccompanied Children (2023–2025)"
)

st.write(
    "This dashboard analyzes historical care-load data "
    "to understand trends, intake patterns, and changes "
    "in the number of unaccompanied children under care."
)

st.divider()


# --------------------------------------------------
# 4. SIDEBAR DATE FILTER
# --------------------------------------------------

st.sidebar.header("Dashboard Filters")

min_date = df["Date"].min().date()
max_date = df["Date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if len(date_range) == 2:

    start_date, end_date = date_range

    filtered_df = df[
        (df["Date"].dt.date >= start_date) &
        (df["Date"].dt.date <= end_date)
    ].copy()

else:
    filtered_df = df.copy()


if filtered_df.empty:
    st.warning("No records available for the selected date range.")
    st.stop()


# --------------------------------------------------
# 5. DATASET OVERVIEW
# --------------------------------------------------

st.header("Dataset Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total Records",
        len(filtered_df)
    )

with col2:
    st.metric(
        "Starting Date",
        str(filtered_df["Date"].min().date())
    )

with col3:
    st.metric(
        "Ending Date",
        str(filtered_df["Date"].max().date())
    )

st.subheader("Dataset Preview")

st.dataframe(
    filtered_df.head(10),
    use_container_width=True
)

st.divider()


# --------------------------------------------------
# 6. KPI CALCULATIONS
# --------------------------------------------------

observed = filtered_df.set_index("Date").copy()

# Calculate days between observations
observed["Days Between Observations"] = (
    observed.index.to_series().diff().dt.days
)

# Calculate care-load change
observed["Change in Care Load"] = (
    observed["Total Children Under Care"].diff()
)

# Calculate daily-equivalent percentage change
observed["Daily Percentage Change"] = (
    observed["Change in Care Load"] /
    observed["Total Children Under Care"].shift(1)
    * 100 /
    observed["Days Between Observations"]
)

# Calculate backlog accumulation rate
observed["Backlog Accumulation Rate"] = (
    observed["Change in Care Load"] /
    observed["Days Between Observations"]
)

# Calculate KPI values
total_care = observed["Total Children Under Care"].mean()

max_care = observed["Total Children Under Care"].max()

min_care = observed["Total Children Under Care"].min()

net_intake = filtered_df["Net Intake Pressure"].mean()

volatility = observed["Daily Percentage Change"].std()

backlog_rate = observed["Backlog Accumulation Rate"].mean()

discharge_ratio = filtered_df["Discharge Offset Ratio"].mean()


# --------------------------------------------------
# 7. KEY PERFORMANCE INDICATORS
# --------------------------------------------------

st.header("Key Performance Indicators")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Average Total Care Load",
        f"{total_care:,.2f}"
    )

with col2:
    st.metric(
        "Maximum Care Load",
        f"{max_care:,.0f}"
    )

with col3:
    st.metric(
        "Minimum Care Load",
        f"{min_care:,.0f}"
    )


col4, col5, col6 = st.columns(3)

with col4:
    st.metric(
        "Average Net Intake Pressure",
        f"{net_intake:,.2f}"
    )

with col5:
    st.metric(
        "Care Load Volatility Index",
        f"{volatility:.2f}"
    )

with col6:
    st.metric(
        "Backlog Accumulation Rate",
        f"{backlog_rate:.2f}"
    )


st.metric(
    "Average Daily Discharge Offset Ratio",
    f"{discharge_ratio:.2f}%"
)

st.caption(
    "These are project-defined analytical indicators. "
    "The discharge offset ratio is the mean of daily ratios."
)

st.divider()


# --------------------------------------------------
# 8. TOTAL CHILDREN UNDER CARE TREND
# --------------------------------------------------

st.header("Total Children Under Care Trend")

fig, ax = plt.subplots(figsize=(12, 5))

ax.plot(
    filtered_df["Date"],
    filtered_df["Total Children Under Care"],
    marker=".",
    linewidth=1
)

ax.set_title("Total Children Under Care Over Time")
ax.set_xlabel("Date")
ax.set_ylabel("Number of Children")

ax.grid(True)

plt.xticks(rotation=45)

st.pyplot(fig)

plt.close(fig)


# --------------------------------------------------
# 9. MONTHLY CARE LOAD ANALYSIS
# --------------------------------------------------

st.header("Monthly Care Load Analysis")

monthly_df = filtered_df.copy()

monthly_df["Month"] = (
    monthly_df["Date"].dt.to_period("M")
)

monthly_care_load = monthly_df.groupby("Month").agg({

    "Children in CBP custody": "mean",

    "Children in HHS Care": "mean",

    "Total Children Under Care": "mean"

})

monthly_care_load.index = (
    monthly_care_load.index.astype(str)
)

st.subheader("Monthly Average Care Load")

st.dataframe(
    monthly_care_load,
    use_container_width=True
)


fig, ax = plt.subplots(figsize=(12, 5))

ax.plot(
    monthly_care_load.index,
    monthly_care_load["Total Children Under Care"],
    marker="o"
)

ax.set_title("Monthly Average Total Children Under Care")
ax.set_xlabel("Month")
ax.set_ylabel("Average Number of Children")

ax.grid(True)

plt.xticks(rotation=90)

plt.tight_layout()

st.pyplot(fig)

plt.close(fig)


# --------------------------------------------------
# 10. HIGHEST AND LOWEST MONTHLY CARE LOAD
# --------------------------------------------------

if not monthly_care_load.empty:

    highest_month = monthly_care_load[
        "Total Children Under Care"
    ].idxmax()

    lowest_month = monthly_care_load[
        "Total Children Under Care"
    ].idxmin()

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Highest Monthly Care Load",
            f"{monthly_care_load.loc[highest_month, 'Total Children Under Care']:,.2f}",
            highest_month
        )

    with col2:
        st.metric(
            "Lowest Monthly Care Load",
            f"{monthly_care_load.loc[lowest_month, 'Total Children Under Care']:,.2f}",
            lowest_month
        )


st.divider()


# --------------------------------------------------
# 11. YEARLY CARE LOAD COMPARISON
# --------------------------------------------------

st.header("Yearly Care Load Comparison")

yearly_care_load = filtered_df.copy()

yearly_care_load["Year"] = (
    yearly_care_load["Date"].dt.year
)

yearly_summary = yearly_care_load.groupby("Year").agg({

    "Total Children Under Care": ["mean", "min", "max"]

})

yearly_summary.columns = [
    "Average Care Load",
    "Minimum Care Load",
    "Maximum Care Load"
]

st.dataframe(
    yearly_summary.round(2),
    use_container_width=True
)


fig, ax = plt.subplots(figsize=(10, 5))

ax.bar(
    yearly_summary.index.astype(str),
    yearly_summary["Average Care Load"]
)

ax.set_title("Yearly Average Total Care Load")
ax.set_xlabel("Year")
ax.set_ylabel("Average Number of Children")

ax.grid(axis="y")

st.pyplot(fig)

plt.close(fig)


st.divider()


# --------------------------------------------------
# 12. NET INTAKE PRESSURE ANALYSIS
# --------------------------------------------------

st.header("Net Intake Pressure Analysis")

fig, ax = plt.subplots(figsize=(12, 5))

ax.plot(
    filtered_df["Date"],
    filtered_df["Net Intake Pressure"]
)

ax.axhline(
    y=0,
    linestyle="--"
)

ax.set_title("Net Intake Pressure Over Time")
ax.set_xlabel("Date")
ax.set_ylabel("Net Intake Pressure")

ax.grid(True)

plt.xticks(rotation=45)

st.pyplot(fig)

plt.close(fig)


# --------------------------------------------------
# 13. CARE LOAD VOLATILITY
# --------------------------------------------------

st.header("Care Load Volatility Analysis")

fig, ax = plt.subplots(figsize=(12, 5))

ax.plot(
    observed.index,
    observed["Daily Percentage Change"]
)

ax.axhline(
    y=0,
    linestyle="--"
)

ax.set_title("Daily-Equivalent Percentage Change in Care Load")
ax.set_xlabel("Date")
ax.set_ylabel("Percentage Change per Day")

ax.grid(True)

plt.xticks(rotation=45)

st.pyplot(fig)

plt.close(fig)


# --------------------------------------------------
# 14. BACKLOG ACCUMULATION RATE
# --------------------------------------------------

st.header("Backlog Accumulation Rate Analysis")

fig, ax = plt.subplots(figsize=(12, 5))

ax.plot(
    observed.index,
    observed["Backlog Accumulation Rate"]
)

ax.axhline(
    y=0,
    linestyle="--"
)

ax.set_title("Backlog Accumulation Rate Over Time")
ax.set_xlabel("Date")
ax.set_ylabel("Change in Children per Day")

ax.grid(True)

plt.xticks(rotation=45)

st.pyplot(fig)

plt.close(fig)


# --------------------------------------------------
# 15. DISCHARGE OFFSET RATIO
# --------------------------------------------------

st.header("Discharge Offset Ratio Analysis")

fig, ax = plt.subplots(figsize=(12, 5))

ax.plot(
    filtered_df["Date"],
    filtered_df["Discharge Offset Ratio"]
)

ax.set_title("Daily Discharge Offset Ratio")
ax.set_xlabel("Date")
ax.set_ylabel("Discharge Offset Ratio (%)")

ax.grid(True)

plt.xticks(rotation=45)

st.pyplot(fig)

plt.close(fig)


# --------------------------------------------------
# 16. DATA QUALITY AND MISSING DATES
# --------------------------------------------------

st.header("Data Quality Analysis")

full_dates = pd.date_range(
    start=df["Date"].min(),
    end=df["Date"].max(),
    freq="D"
)

missing_dates = len(full_dates) - df["Date"].nunique()

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Available Records",
        df["Date"].nunique()
    )

with col2:
    st.metric(
        "Expected Calendar Days",
        len(full_dates)
    )

with col3:
    st.metric(
        "Missing Calendar Dates",
        missing_dates
    )

st.info(
    "Missing calendar dates are not automatically filled with zero. "
    "Only dates with available observations are used in the analysis."
)


# --------------------------------------------------
# 17. PROJECT FINDINGS
# --------------------------------------------------

st.header("Project Findings")

st.write(
    """
    - The care-load analysis identifies changes in the number
      of children under CBP custody and HHS care.

    - Net intake pressure compares daily apprehensions with
      daily HHS discharges.

    - The volatility index measures fluctuations in the
      observed care load.

    - The backlog accumulation rate measures the change
      in total care load between available observations.

    - The discharge offset ratio compares daily HHS
      discharges with daily apprehensions.
    """
)


# --------------------------------------------------
# 18. PROJECT LIMITATIONS
# --------------------------------------------------

st.header("Project Limitations")

st.write(
    """
    1. The dataset contains missing calendar dates.

    2. The official maximum system capacity is not provided.

    3. The analysis uses historical data from 2023 to 2025.

    4. The calculated KPIs are project-defined indicators.

    5. Daily apprehensions and HHS discharges may not represent
       movements of the same group of children.

    6. The dataset does not explain the reasons behind changes
       in the care load.
    """
)


# --------------------------------------------------
# 19. FOOTER
# --------------------------------------------------

st.divider()

st.write(
    "System Capacity & Care Load Analytics | "
    "Machine Learning and Data Analytics Project"
)