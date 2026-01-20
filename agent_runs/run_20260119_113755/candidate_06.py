import pandas as pd
import plotly.express as px
import matplotlib
matplotlib.use('Agg')
import os

# Load the data
df = pd.read_csv('data.csv')

# Clean the year-month headers
df.columns = [col.replace('M', '') for col in df.columns[1:]]

# Process the 12 inflation subgroups
inflation_subgroups = df.iloc[:, 1:].columns

# Create a new dataframe with the inflation subgroups
inflation_df = df[['item'] + inflation_subgroups.tolist()]

# Melt the dataframe to long format
inflation_df = pd.melt(inflation_df, id_vars=['item'], var_name='year_month', value_name='inflation')

# Convert year-month to datetime
inflation_df['year_month'] = inflation_df['year_month'].str.replace('M', '')
inflation_df['year_month'] = inflation_df['year_month'].str.zfill(6)
inflation_df['year_month'] = pd.to_datetime(inflation_df['year_month'], format='%Y%M')

# Create a Plotly visualization
fig = px.line(inflation_df, x='year_month', y='inflation', color='item', line_group='item')

# Save the visualization as a PNG
fig.update_layout(width=3840, height=2160)
fig.write_image('output.png')