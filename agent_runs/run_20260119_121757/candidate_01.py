import pandas as pd
import plotly.express as px

# Load the dataset
df = pd.read_csv('data.csv')

# Clean month columns
for col in df.columns[1:]:
    df[col] = df[col].str.replace('M', '')

# Convert month columns to datetime
df['item'] = pd.Categorical(df['item'])
df['item'] = df['item'].cat.codes

# Melt the dataframe to handle 12 inflation subgroups
df_melted = pd.melt(df, id_vars=['item'], var_name='month', value_name='inflation')

# Plot the data
fig = px.line(df_melted, x='month', y='inflation', color='item', title='Inflation Index Subgroups')

# Save the plot as a 3840x2160 PNG
fig.update_layout(width=3840, height=2160)
fig.write_image('output.png')

# Print the dataframe
print(df)