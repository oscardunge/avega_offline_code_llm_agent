import os
import pandas as pd
import plotly.express as px
from io import BytesIO
from matplotlib.pyplot import close as matplotlib_close
from matplotlib.backends.backend_agg import FigureCanvasAgg as MatplotlibFigureCanvas

# Join path to data file safely
data_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data.csv')

# Load the dataset
df = pd.read_csv(data_path)

# Clean year-month columns (remove the 'M')
cleaned_columns = [col for col in df if col[0] != 'Y'] + ['Year']
df = df[cleaned_columns]
df['YearMonth'] = df['Year'].apply(lambda x: str(x) + df['Month'].apply(lambda y: str(y).zfill(2)))
df.rename({'YearMonth': 'YearMonthClean'}, axis=1, inplace=True)
df.drop('Month', axis=1, inplace=True)

# Rearrange columns
df = df[['YearMonthClean'] + [col for col in df if col not in ['YearMonthClean']]]
df['YearMonthClean'] = pd.to_datetime(df['YearMonthClean'], format='%Y%m')

# Clean headers, converting from 'YYYYMM' to 'YYMMDD'
df['YearMonthClean'] = df['YearMonthClean'].apply(lambda x: x.strftime('%Y%d%m'))
df.columns = df.columns.str.replace('YearMonthClean', 'Date')

# Process the 12 inflation index subgroups
subgroups = ['CPIAUCSL', 'CPIW', 'CPI-U', 'CPI-W', 'CPIALL',
             'CPI-ALICE', 'CPI-E', 'CPI-WLE', 'CPI-U-X1',
             'CPI-W-X1', 'CPI-U-RR']

# Create a Plotly figure with matplotlib to clean row 1, column 2 onward
fig = px.line(df[subgroups], x='Date', y=subgroups)
fig_matplotlib = fig.to_matplotlib_figure()
fig_matplotlib.suptitle('Inflation Index Subgroups')
fig_matplotlib.get_xaxis().set_major_formatter(matplotlib.dates.DateFormatter("%Y%m"))
fig_matplotlib.get_yaxis().set_major_formatter(matplotlib.ticker.StrMethodFormatter('{x:,.2f}'))
fig_matplotlib.autofmt_xdate()

# Convert matplotlib figure to plotly figure
plotly_figure = MatplotlibFigureCanvas(fig_matplotlib).get_images()[0]._data[0]
fig_png = plotly_figure.tobytes('png', dpi=180)
fig_buffer = BytesIO()
fig_buffer.write(fig_png)
fig_buffer.seek(0)

# Save as 3840x2160 PNG as 'output.png' (headless mode)
plotly.offline.plot(fig, auto_open=False, filename='output.png', image_format="png", image_width=3840, image_height=2160, image_bytes_to_write=fig_buffer.getvalue())
matplotlib_close()