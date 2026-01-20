import pandas as pd
import plotly.express as px

# Load the data
df = pd.read_csv('data.csv')

# Clean the year-month headers
df.columns = [col.replace('M', '') for col in df.columns[1:]]

# Process the 12 inflation subgroups
inflation_subgroups = ['all_items', 'food', 'energy', 'shelter', 'apparel', 'transportation', 'medical_care', 
                       'recreation', 'education', 'personal_care', 'other_goods', 'other_services']

# Create a new dataframe with the inflation subgroups
inflation_df = df[inflation_subgroups]

# Melt the dataframe to long format
inflation_df = pd.melt(inflation_df, id_vars=['item'], var_name='year_month', value_name='inflation')

# Convert year-month to datetime
inflation_df['year_month'] = pd.to_datetime(inflation_df['year_month'], format='%Y%M')

# Create a Plotly visualization
fig = px.line(inflation_df, x='year_month', y='inflation', color='item', line_group='item')

# Save the visualization as a PNG
fig.update_layout(width=3840, height=2160)
fig.write_image('output.png')