import pandas as pd
import plotly.express as px
import os

# Load the dataset
df = pd.read_csv('data.csv')

# Clean the year-month columns
df.columns = [col.replace('M', '') for col in df.columns[1:]]

# Create a figure for each subgroup
for i, col in enumerate(df.columns[1:]):
    fig = px.bar(df, x='item', y=col, title=f'Inflation Index {i+1}')
    fig.update_layout(
        width=3840,
        height=2160,
        margin=dict(l=50, r=50, t=100, b=50)
    )
    fig.write_image(f'inflation_{i+1}.png')