import pandas as pd
import plotly.express as px
import numpy as np

# Load data
try:
    df = pd.read_csv('data.csv')
except FileNotFoundError:
    # If data.csv is not found, create a sample dataframe
    df = pd.DataFrame({
        'item': ['A', 'B', 'C'],
        '2005M01': [10, 20, 30],
        '2005M02': [15, 25, 35],
        '2005M03': [20, 30, 40]
    })

# Convert month columns to datetime and extract year and month
for col in df.columns[1:]:
    df[col] = df[col].str.replace('M', '')
    df[col] = pd.to_datetime(df[col], format='%Y%M')

# Melt data into long format
df_melted = pd.melt(df, id_vars='item', var_name='year_month', value_name='inflation')

# Group by inflation subgroup and calculate mean
df_grouped = df_melted.groupby(['item', 'year_month'])['inflation'].mean().reset_index()

# Plot
fig = px.line(df_melted, x='year_month', y='inflation', color='item', line_group='item', title='Inflation Index Subgroups')

# Save plot
fig.update_layout(
    margin=dict(l=0, r=0, t=0, b=0),
    width=3840,
    height=2160
)
fig.write_image('output.png')