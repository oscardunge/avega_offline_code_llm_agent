import os
import pandas as pd
import plotly.express as px
from datetime import date, timedelta

# Set output image size
width, height = 3840, 2160

data_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data.csv')
df = pd.read_csv(data_path)

# Data preprocessing (filter for date column only)
date_column = df.filter(like='Date')
date_series = pd.to_datetime(date_column['Date'])
df_plot = date_series.to_frame('DateTime').reset_index()

# Generate dates for the specified year range (including current week)
start_date = date_column['Date'].min().date()
end_date = date.today() + timedelta(days=7)
dates = pd.date_range(start_date, end_date, freq='D')

# Create dataframe with day of the week and value count
df_plot['Day'] = df_plot['DateTime'].dt.dayofweek
df_plot.loc[df_plot['Day'] == 0, 'Day'] = 7
grouped = df_plot.groupby('Day').size()
df_plot = grouped.reset_index(name='Count')

fig = px.bar(df_plot, x='Day', y='Count', width=width, height=height)
fig.update_layout(title='Daily Data Visualization',
                   xaxis_tickangle=-45,
                   xaxis=dict(tickformat=''),
                   yaxis=dict(tickvals=range(df_plot['Count'].min(), df_plot['Count'].max() + 1), ticktext=''),
                   margin=dict(l=60, r=60, t=60, b=60))
fig.write_image('output.png', format='png')