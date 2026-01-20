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
inflation_subgroups = ['all_items', 'food', 'energy', 'shelter', 'apparel', 'transportation', 'medical_care', 
                       'recreation', 'education', 'personal_care', 'other_goods', 'other_services']

# Create a new dataframe with the inflation subgroups
inflation_df = df[inflation_subgroups]

# Convert year-month to datetime
inflation_df['year_month'] = inflation_df.iloc[:, 0].str.replace('M', '').astype(int).astype(str)
inflation_df = inflation_df.melt(id_vars=['item'], var_name='year', value_name='inflation')

# Create a Plotly visualization
fig = px.line(inflation_df, x='year', y='inflation', color='item', line_group='item')

# Save the visualization as a PNG
fig.update_layout(width=3840, height=2160)
fig.write_image('output.png')