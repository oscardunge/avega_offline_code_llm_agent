import os
import pandas as pd
import plotly.graph_objects as go
from plotly.offline import plot

# Join path to data file safely
data_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data.csv')

# Load the dataset
df = pd.read_csv(data_path)

# Clean year-month columns (remove the 'M')
cleaned_columns = [col for col in df.columns if col[0] != 'Y'] + ['Year']
df = df[cleaned_columns]
df['YearMonth'] = df['Year'].apply(lambda x: str(x) + df['Month'].apply(lambda y: str(y).zfill(2)))
df.rename({'YearMonth': 'YearMonthClean'}, axis=1, inplace=True)
df.drop('Month', axis=1, inplace=True)

# Rearrange columns
df = df[['YearMonthClean'] + [col for col in df.columns if col not in ['YearMonthClean']]]
df['YearMonthClean'] = pd.to_datetime(df['YearMonthClean'], format='%Y%m')

# Clean headers, converting from 'YYYYMM' to 'YYMMDD'
df['YearMonthClean'] = df['YearMonthClean'].apply(lambda x: x.strftime('%Y%d%m'))
df.columns = df.columns.str.replace('YearMonthClean', 'Date')

# Process the 12 inflation index subgroups
subgroups = ['CPIAUCSL', 'CPIW', 'CPI-U', 'CPI-W', 'CPIALL',
             'CPI-ALICE', 'CPI-E', 'CPI-WLE', 'CPI-U-X1',
             'CPI-W-X1', 'CPI-U-RR']

# Create a Plotly figure
fig = go.Figure()
for subgroup in subgroups:
    series = df[subgroup]
    fig.add_trace(go.Scatter(x=df['Date'], y=series, name=subgroup))

# Configure layout and axis settings for the figure
fig.update_layout(
    title='Inflation Index Subgroups',
    xaxis_title='Year-Month (YYMMDD)',
    yaxis_title='Index',
    height=2160,
    width=3840,
)

# Save as 3840x2160 PNG as 'output.png' (headless mode)
plot(fig, auto_open=False, filename='output.png')