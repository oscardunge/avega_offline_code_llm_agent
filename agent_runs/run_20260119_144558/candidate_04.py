import os
import pandas as pd
import plotly.express as px

# Safe path join to load the data
data_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data.csv')
data = pd.read_csv(data_path)

# Check if there are any NaN values in the dataset
if not data.isnull().values.any():
    # Create a Plotly figure with subplots for each subgroup using plotly.express
    fig = px.line(data, x='Year-Month', y=list(data.columns)[2:], title="Inflation Index Subgroups", width=3840, height=2160)

    # Set layout properties and save the plot as a 4K PNG
    fig.update_layout(
        xaxis_title='Year-Month',
        yaxis_title='Inflation Index'
    )
    fig.write_image('output.png', format='png', scale=5)
else:
    print("The dataset contains NaN values and cannot be processed.")