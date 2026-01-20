import pandas as pd
import plotly.express as px
import os

# Load the data
df = pd.read_csv('data.csv')

# Remove 'M' from month columns
for col in df.columns[1:]:
    df[col] = df[col].astype(str).str.replace('M', '')

# Convert month columns to datetime
for col in df.columns[1:]:
    df[col] = pd.to_datetime(df[col], format='%Y%m')

# Melt the dataframe to handle 12 inflation subgroups
df = pd.melt(df, id_vars=['item'], var_name='year_month', value_name='inflation')

# Create a figure using Plotly
fig = px.bar(df, x='year_month', y='inflation', color='item', barmode='group')

# Set figure properties
fig.update_layout(
    width=3840,
    height=2160,
    margin=dict(l=0, r=0, t=0, b=0)
)

# Save the figure as a PNG
fig.write_image('output.png')