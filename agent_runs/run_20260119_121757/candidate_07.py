import pandas as pd
import plotly.express as px
import os

# Load the dataset
if not os.path.exists('data.csv'):
    print("Error: File 'data.csv' not found.")
    exit()

try:
    df = pd.read_csv('data.csv')

    # Clean month columns
    df.columns = [col.replace('M', '') for col in df.columns]

    # Melt the dataframe to handle 12 inflation subgroups
    df_melted = pd.melt(df, id_vars=['item'], var_name='month', value_name='inflation')

    # Plot the data
    fig = px.line(df_melted, x='month', y='inflation', color='item', title='Inflation Index Subgroups')

    # Save the plot as a 3840x2160 PNG
    fig.update_layout(width=3840, height=2160)
    fig.write_image('output.png')
except pd.errors.EmptyDataError:
    print("Error: File 'data.csv' is empty.")
    exit()
except pd.errors.ParserError:
    print("Error: Unable to parse file 'data.csv'.")
    exit()