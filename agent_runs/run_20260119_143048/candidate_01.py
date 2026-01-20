import os
import pandas as pd
import plotly.graph_objects as go
from plotly.offline import plot

# Join path to data file safely
data_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data.csv')

# Load the dataset
df = pd.read_csv(data_path)

# Clean year-month columns (remove the 'M')
df.columns = df.columns.str.replace('M', '')

# Process the 12 inflation index subgroups
subgroups = ['CPIAUCSL', 'CPIW', 'CPI-U', 'CPI-W', 'CPIALL',
             'CPI-ALICE', 'CPI-E', 'CPI-WLE', 'CPI-U-X1',
             'CPI-W-X1', 'CPI-U-RR']

# Create a Plotly figure
fig = go.Figure()
for subgroup in subgroups:
    series = df[subgroup]
    fig.add_trace(go.Scatter(y=series, name=subgroup))

# Configure layout and axis settings for the figure
fig.update_layout(
    title='Inflation Index Subgroups',
    xaxis_title='Year-Month',
    yaxis_title='Index',
    height=2160,
    width=3840,
)

# Save as 3840x2160 PNG as 'output.png' (headless mode)
plot(fig, auto_open=False, filename='output.png')