import os
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Safe path join to load the data
data_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data.csv')
data = pd.read_csv(data_path)

# Check if there are any NaN values in the dataset
if not data.isnull().values.any():
    # Extract subgroup names and process the 12 inflation index subgroups
    subgroups = data.iloc[1, 1:].tolist()
    inflation_data = data.iloc[2:, 2:]

    # Create a Plotly figure with subplots for each subgroup
    fig = make_subplots(rows=len(inflation_data), cols=1, shared_xaxes=True, vertical_spacing=0.02)

    for i, s in enumerate(subgroups):
        fig.add_trace(go.Scatter(x=data.iloc[:, 0], y=inflation_data[i], name=s), row=i + 1, col=1)

    # Set layout properties and save the plot as a 4K PNG
    fig.update_layout(
        title='Inflation Index Subgroups',
        xaxis_title='Year-Month',
        yaxis_title='Inflation Index',
        height=2160,
        width=3840
    )
    fig.write_image('output.png', format='png', scale=5)
else:
    print("The dataset contains NaN values and cannot be processed.")