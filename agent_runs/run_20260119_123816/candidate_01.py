import os
import pandas as pd
import plotly.express as px

# Load data
data_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data.csv')
df = pd.read_csv(data_path)

# Clean year-month columns
df['year_month'] = df['year_month'].str.replace('M', '')

# Process inflation index subgroups
inflation_subgroups = df.groupby('year_month')['inflation_index'].mean().reset_index()

# Create Plotly figure
fig = px.line(inflation_subgroups, x='year_month', y='inflation_index', title='Inflation Index Over Time')

# Export PNG
fig.update_layout({'width': 3840, 'height': 2160})
fig.write_image('output.png')