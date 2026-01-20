import pandas as pd
import plotly.express as px
import os

# Load the dataset
df = pd.read_csv('data.csv')

# Clean the year-month columns
df.columns = [col.replace('M', '') for col in df.columns[1:]]

# Select the first 12 columns (assuming the first 12 columns are the 12 subgroups)
df = df[['item'] + df.columns[:12].tolist()]

# Create a bar chart for each subgroup
fig = px.bar(df, x='item', y=df.columns[1], title='Inflation Index')

# Update the layout for a 4K resolution
fig.update_layout(
    width=3840,
    height=2160,
    margin=dict(l=50, r=50, t=100, b=50)
)

# Save the figure as a PNG
fig.write_image('output.png')