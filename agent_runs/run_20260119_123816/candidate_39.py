import os
import pandas as pd
import plotly.express as px

data_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data.csv')
df = pd.read_csv(data_path, encoding='latin1')

if 'year_month' in df.columns:
    df['year'] = df['year_month'].str.replace('M', '')
    df['year'] = df['year'].str.zfill(6)
    df = df.drop('year_month', axis=1)

df['year'] = df['year_month'].str.replace('M', '').str.zfill(6)
inflation_subgroups = df.groupby('year')['inflation_index'].mean().reset_index()

fig = px.line(inflation_subgroups, x='year', y='inflation_index', title='Inflation Index Over Time')
fig.update_layout({'width': 3840, 'height': 2160})
fig.write_image('output.png')