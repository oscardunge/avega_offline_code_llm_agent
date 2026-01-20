import pandas as pd
import plotly.express as px
import os
import subprocess

# Install required packages
subprocess.run(["pip", "install", "pandas", "plotly"])

# Load the data
df = pd.read_csv('data.csv')

# Remove 'M' from month columns
df = df.melt(id_vars=['item'], var_name='year_month', value_name='inflation')
df['year_month'] = df['year_month'].astype(str).str.replace('M', '')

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