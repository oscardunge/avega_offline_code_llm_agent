import os
import pandas as pd
import plotly.graph_objects as go
from io import BytesIO

# Join path to data file safely
data_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data.csv')

# Load the dataset
df = pd.read_csv(data_path)

# Clean year-month columns (remove the 'M')
cleaned_columns = [col for col in df if col[0] != 'Y'] + ['Year']
df = df[cleaned_columns]
df['YearMonth'] = df['Year'].apply(lambda x: str(x) + df['Month'].apply(lambda y: str(y).zfill(2)))
df.rename({'YearMonth': 'YearMonthClean'}, axis=1, inplace=True)
df.drop('Month', axis=1, inplace=True)

# Rearrange columns
df = df[['YearMonthClean'] + [col for col in df if col not in ['YearMonthClean']]]
df['YearMonthClean'] = pd.to_datetime(df['YearMonthClean'], format='%Y%m')

# Clean headers, converting from 'YYYYMM' to 'YYMMDD'
df['YearMonthClean'] = df['YearMonthClean'].apply(lambda x: x.strftime('%Y%d%m'))
df.columns = df.columns.str.replace('YearMonthClean', 'Date')

# Process the 12 inflation index subgroups
subgroups = ['CPIAUCSL', 'CPIW', 'CPI-U', 'CPI-W', 'CPIALL',
             'CPI-ALICE', 'CPI-E', 'CPI-WLE', 'CPI-U-X1',
             'CPI-W-X1', 'CPI-U-RR']

# Create a Plotly figure
fig = go.Figure(data=[go.Scatter(x=df['Date'], y=df[subgroups].values, mode='lines')])
fig.update_layout(title='Inflation Index Subgroups', xaxis_type='date', xaxis_title="Date", yaxis_title="Index")
fig.update_xaxes(rangeslider_visible=False)
fig.update_yaxes(tickformat=lambda x: '{:,.2f}'.format(x))

# Save as 3840x2160 PNG as 'output.png' (headless mode)
fig.write_image('output.png', format='png', width=3840, height=2160)