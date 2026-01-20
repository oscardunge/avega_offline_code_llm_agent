import os
import pandas as pd
import plotly.graph_objects as go

# Safe path join to load the data
data_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data.csv')

# Load and clean the dataset
df = pd.read_csv(data_path, encoding='latin-1')  # Change encoding to latin-1 if necessary
cleaned_columns = df.iloc[0].apply(lambda x: x if x != 'M' else None).dropna().to_list()
df.iloc[0] = cleaned_columns[1:]  # Ignore the first column, which should be the index
df = df[cleaned_columns]

# Prepare data for plotly figure
fig = make_subplots(rows=len(df.columns), cols=1, shared_xaxes=True, vertical_spacing=0.05)
for i, col in enumerate(df):
    fig.add_trace(go.Bar(x=df.index, y=df[col]), row=i+1, col=1)

# Configure layout and save the figure as 4K PNG
fig.update_layout(
    title='Inflation Index - 2005',
    xaxis_title='Month',
    height=816*len(df.columns),
    width=3840,
)
fig.write_image('output.png', format='png', width=3840, height=2160)