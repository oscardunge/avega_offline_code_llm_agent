import pandas as pd
import plotly.express as px
import os

if os.path.exists('data.csv'):
    try:
        df = pd.read_csv('data.csv')
        df = df.set_index('item')
        df.columns = [col.replace('M', '') for col in df.columns]
        df_melted = pd.melt(df, var_name='month', value_name='inflation')
        fig = px.line(df_melted, x='month', y='inflation', color='variable', title='Inflation Index Subgroups')
        fig.update_layout(width=3840, height=2160)
        fig.write_image('output.png')
    except Exception as e:
        print(f"An error occurred: {e}")
else:
    print("Error: File 'data.csv' not found.")