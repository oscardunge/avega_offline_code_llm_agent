import os
import pandas as pd
import plotly.express as px
from io import BytesIO

# Join path to data file safely
data_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data.csv')

# Load the dataset
df = pd.read_csv(data_path)

# Ensure that the columns Year, CPIAUCSL, CPIW, CPI-U, CPI-W, CPIALL,
# CPI-ALICE, CPI-E, CPI-WLE, CPI-U-X1, CPI-W-X1, CPI-U-RR exist in the dataset.
df = df[['Year', 'CPIAUCSL', 'CPIW', 'CPI-U', 'CPI-W', 'CPIALL',
         'CPI-ALICE', 'CPI-E', 'CPI-WLE', 'CPI-U-X1',
         'CPI-W-X1', 'CPI-U-RR']]

# Clean year-month columns (remove the 'M')
df['YearMonth'] = df['Year'].astype(str) + df['Month'].astype(str).str.zfill(2)
df['YearMonthClean'] = pd.to_datetime(df['YearMonth'], format='%Y%m', errors='coerce')

# Clean headers, converting from 'YYYYMM' to 'YYMMDD'.
df.loc[df['YearMonthClean'].isnull(), 'YearMonth'] = df['YearMonth'].apply(lambda x: x[:6] + '01')
df['YearMonthClean'] = pd.to_datetime(df['YearMonth'], format='%Y%m', errors='coerce').astype('datetime64[ns]')

# Create a Plotly figure using plotly.express library
fig = px.line(df, x='YearMonthClean', y=list(set(df.columns) - {'YearMonthClean'}), title="Inflation Index Subgroups")
fig.update_xaxes(rangeslider_visible=False)
fig.update_yaxes(tickformat=lambda x: '{:,.2f}'.format(x))

# Save as 3840x2160 PNG as 'output.png' (headless mode)
fig.write_image('output.png', format='png', width=3840, height=2160)