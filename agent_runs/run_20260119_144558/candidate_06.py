import os
import pandas as pd
import plotly.graph_objects as go
from datetime import date, timedelta

# Set output image size
width, height = 3840, 2160

data_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data.csv')
df = pd.read_csv(data_path)

# Generate dates for the specified year range
start_date = date(df['Year'].min(), 1, 1)
end_date = df['Date'].max().to_pydatetime() + timedelta(days=7)
dates = pd.date_range(start_date, end_date, freq='D')

# Create dataframe with date and value
df_plot = df[['Date', 'Value']]
df_plot['Day'] = df_plot['Date'].dt.dayofweek
df_plot.loc[df_plot['Day'] == 0, 'Day'] = 7

# Prepare plot data
data = go.Scatter(x=df_plot['Day'], y=df_plot['Value'], mode='lines')

# Set figure properties
fig = go.Figure(data=[data],
                layout=go.Layout(
                    title='Daily Data Visualization',
                    xaxis=dict(title='Day of the Week', tickangle=-45, tickformat=''),
                    yaxis=dict(tickvals=range(df['Value'].min(), df['Value'].max() + 1), ticktext=''),
                    margin=go.layout.Margin(l=60, r=60, t=60, b=60),
                    height=height, width=width
                ))

# Save figure as PNG image
fig.write_image('output.png', format='png')