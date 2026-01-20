import pandas as pd
import plotly.express as px

# Load data
df = pd.read_csv('data.csv')

# Clean year-month headers
df.columns = [col.replace('M', '') if col != 'item' else col for col in df.columns]

# Process inflation subgroups
inflation_subgroups = df.columns[1:]
df[inflation_subgroups] = df[inflation_subgroups].replace(',', '', regex=True)

# Create Plotly visualization
fig = px.line(df, x='2005', y=inflation_subgroups, title='Inflation Subgroups')

# Save visualization
fig.write_image('output.png', width=3840, height=2160)