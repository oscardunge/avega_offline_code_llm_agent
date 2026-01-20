import os
import pandas as pd
import plotly.express as px

# Safe path join to load the data
data_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data.csv')

# Load and clean the dataset
df = pd.read_csv(data_path)
cleaned_columns = df.iloc[0].apply(lambda x: x if x != 'M' else None).dropna().to_list()
df.iloc[0] = cleaned_columns
df = df[cleaned_columns]

# Prepare data for plotly figure
fig = px.bar(df, x='index', y=df.columns)

# Configure layout and save the figure as 4K PNG
fig.write_image('output.png', width=3840, height=2160, auto_open=False)