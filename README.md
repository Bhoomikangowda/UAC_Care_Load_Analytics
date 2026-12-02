System Capacity & Care Load Analytics for Unaccompanied Children

Project Overview

This project analyzes historical data related to unaccompanied children in CBP custody and HHS care from 2023 to 2025.

The main objective is to understand care-load patterns, monitor changes in the number of children under care, and identify trends that can support better resource planning.

The project uses Python for data analysis and Streamlit to build an interactive dashboard.

Objectives

- Analyze historical care-load data.
- Understand trends in CBP custody and HHS care.
- Calculate important performance indicators.
- Identify fluctuations in total care load.
- Present findings through charts and an interactive dashboard.

Technologies Used

- Python
- Pandas
- NumPy
- Matplotlib
- Streamlit
- Jupyter Notebook
- Excel

Key Performance Indicators (KPIs)

1. Total Children Under Care: Combined number of children in CBP custody and HHS care.
2. Net Intake Pressure: Difference between new apprehensions and children discharged from HHS care.
3. Care Load Volatility Index: Measures fluctuations in care load using the standard deviation of percentage changes adjusted for elapsed days.
4. Backlog Accumulation Rate: Measures the change in total care load per elapsed day.
5. Discharge Offset Ratio: Compares children discharged from HHS care with newly apprehended children.

Project Features

- Data cleaning and preprocessing.
- Exploratory Data Analysis (EDA).
- Time-series analysis.
- KPI calculations.
- Monthly and yearly trend analysis.
- Interactive Streamlit dashboard.
- Visual representation of important findings.

Project Structure

UAC_Care_Load_Analytics/
│
├── UAC_Care_Load_Analytics.ipynb
├── app.py
├── excel.xlsx
├── requirements.txt
└── README.md

Installation and Execution

1. Clone the repository

git clone YOUR_GITHUB_REPOSITORY_LINK

2. Open the project folder

cd UAC_Care_Load_Analytics

3. Install the required libraries

pip install -r requirements.txt

4. Run the Streamlit dashboard

streamlit run app.py

Important Findings

- Average Total Care Load: 6,232.77
- Maximum Care Load: 11,762
- Minimum Care Load: 2,002
- Average Net Intake Pressure: -79.88
- Care Load Volatility Index: 1.15
- Backlog Accumulation Rate: 14.21
- Average Daily Discharge Offset Ratio: 250.32%

Limitations

- The dataset contains 720 observations, with 355 calendar dates having no recorded observations.
- Missing dates are not automatically treated as zero.
- The dataset does not provide an official system capacity limit.
- The calculated KPIs are project-defined indicators.
- Daily apprehensions and HHS discharges may not represent the same group of children or timing.

Conclusion

This project provides an analytical view of historical care-load patterns using Python and data visualization. The interactive dashboard helps users explore important indicators and understand changes in the care system over time.