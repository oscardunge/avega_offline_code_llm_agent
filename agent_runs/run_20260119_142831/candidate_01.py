import os
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Safe path join to load the data
data_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data.csv')

# Load and clean the dataset
df = pd.read_csv(data_path)
df = df.rename(columns={'2005M01': '200501', '2005M02': '200502', ..., '2005M12': '200512'})

# Prepare data for subplots
fig = make_subplots(rows=len(df.columns), cols=1, shared_xaxes=True, vertical_spacing=0.05)
for i, col in enumerate(df):
    fig.add_trace(go.Bar(x=df.index, y=df[col]), row=i+1, col=1)

# Configure layout and save figure
fig.update_layout(
    title='Inflation Index - 2005',
    xaxis_title='Month',
    height=816*len(df.columns),
    width=3840,
)
fig.write_image('output.png', width=3840, height=816*len(df.columns))