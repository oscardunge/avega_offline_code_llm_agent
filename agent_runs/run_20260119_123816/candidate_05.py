import os
import pandas as pd
import plotly.express as px

data_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data.csv')
df = pd.read_csv(data_path, encoding='latin1')

# Check if 'year_month' column exists
if 'year_month' in df.columns:
    df['year_month'] = df['year_month'].str.replace('M', '')
    # Clean year-month headers
    df['year_month'] = df['year_month'].str.zfill(6)

inflation_subgroups = df.groupby('year_month')['inflation_index'].mean().reset_index()

fig = px.line(inflation_subgroups, x='year_month', y='inflation_index', title='Inflation Index Over Time')

fig.update_layout({'width': 3840, 'height': 2160})
fig.write_image('output.png')