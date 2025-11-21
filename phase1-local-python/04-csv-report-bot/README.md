# Project 4: CSV Report Bot

## Overview
A data analysis tool that reads CSV/Excel files and generates comprehensive reports with summaries, groupings, and statistics.

## What You'll Learn
- **Pandas Library**: Working with DataFrames (the heart of data analysis in Python)
- **Data Aggregation**: Using `groupby()` to calculate totals per category
- **File Formats**: Reading both CSV and Excel files
- **Report Generation**: Creating formatted text output with timestamps

## The Hard Part
**Challenge**: Installing Pandas (it's a large library) and understanding "DataFrames."

**What is a DataFrame?**
Think of it as an Excel spreadsheet in Python - rows and columns of data with powerful analysis tools.

**Solution**: Pandas is pre-installed in most data science environments. If not, `pip install pandas` handles it. The learning curve is worth it!

## Setup

```bash
cd phase1-local-python/04-csv-report-bot
pip install -r requirements.txt
```

## Usage

### Create Sample Data
```bash
python csv_report_bot.py
# Choose option 1
```

This creates `data/sales_data.csv` with sample sales records.

### Analyze Data
```bash
# Choose option 2
# Select the file to analyze
```

The bot will:
1. Load the CSV/Excel file
2. Perform analysis (totals, averages, groupings)
3. Generate a report in `reports/report_TIMESTAMP.txt`
4. Display the report on screen

### View Files
```bash
# Choose option 3
```

Shows all data files and generated reports.

## How It Works

### Sample Data Structure
```csv
Date,Product,Sales,Quantity,Region
2025-11-01,Laptop,1200,1,North
2025-11-02,Mouse,25,2,South
2025-11-03,Keyboard,75,1,East
```

### Analysis Process
```python
# 1. Load data
df = pd.read_csv('data/sales_data.csv')

# 2. Total sales
total = df['Sales'].sum()  # Adds up entire column

# 3. Sales by product (the key operation!)
by_product = df.groupby('Product')['Sales'].sum()
# Result: {'Laptop': 3600, 'Mouse': 75, 'Keyboard': 150}

# 4. Convert to dictionary for report
sales_dict = by_product.to_dict()
```

### Key Pandas Operations

#### Reading Files
```python
df = pd.read_csv('file.csv')        # CSV
df = pd.read_excel('file.xlsx')     # Excel
```

#### Basic Statistics
```python
df['Sales'].sum()      # Total
df['Sales'].mean()     # Average
df['Sales'].max()      # Maximum
df['Sales'].min()      # Minimum
```

#### Grouping (The Power Move!)
```python
# Group by Product and sum Sales
df.groupby('Product')['Sales'].sum()

# Multiple aggregations
df.groupby('Product').agg({
    'Sales': 'sum',
    'Quantity': 'sum'
})
```

#### Date Handling
```python
df['Date'] = pd.to_datetime(df['Date'])  # Convert to datetime
df.groupby(df['Date'].dt.month)['Sales'].sum()  # Monthly totals
```

## Sample Report Output

```
================================================================================
SALES REPORT - Generated: 2025-11-21 14:30:00
================================================================================

OVERVIEW
--------------------------------------------------------------------------------
Total Records: 10
Columns: Date, Product, Sales, Quantity, Region
Date Range: 2025-11-01 to 2025-11-10

SALES SUMMARY
--------------------------------------------------------------------------------
Total Sales:    $    3,425.00
Average Sales:  $      342.50
Maximum Sale:   $    1,200.00
Minimum Sale:   $       25.00

SALES BY PRODUCT
--------------------------------------------------------------------------------
Laptop               $    3,600.00  (Qty: 3)
Monitor              $      600.00  (Qty: 2)
Keyboard             $      150.00  (Qty: 3)
Mouse                $       75.00  (Qty: 6)
```

## Challenges to Try

1. **Export to Excel**: Use `df.to_excel()` to create a formatted Excel report
2. **Charts**: Use `matplotlib` to generate sales graphs
3. **Trend Analysis**: Calculate month-over-month growth
4. **Outlier Detection**: Flag unusually high/low sales
5. **Email Reports**: Send the report via email automatically

## Common Pitfalls

1. **Module Not Found**: Run `pip install pandas openpyxl` first
2. **Empty DataFrame**: Check if file path is correct and file has data
3. **Column Names**: Case-sensitive! "Sales" ≠ "sales"
4. **Date Parsing**: Use `pd.to_datetime()` for date operations
5. **Large Files**: Pandas can handle millions of rows, but loads entire file into memory

## Working with Your Own Data

### Adding Your CSV Files
```bash
# Copy your CSV to the data/ folder
cp ~/Downloads/my_sales.csv data/

# Run the bot and analyze
python csv_report_bot.py
# Choose option 2
```

### Required Column Names
The bot looks for these columns (case-sensitive):
- `Sales` - for sales totals
- `Product` - for product grouping
- `Region` - for regional analysis
- `Date` - for date-based analysis
- `Quantity` - for quantity totals

### Customizing for Your Data
Edit `analyze_data()` function to match your column names:
```python
if "Revenue" in df.columns:  # Your column name
    analysis["total_revenue"] = df["Revenue"].sum()
```

## Understanding DataFrames

### What is a DataFrame?
```python
# Like a dictionary of lists
data = {
    "Name": ["Alice", "Bob", "Charlie"],
    "Age": [25, 30, 35],
    "Sales": [100, 200, 150]
}
df = pd.DataFrame(data)

# Access columns
print(df["Name"])        # Series (single column)
print(df[["Name", "Age"]])  # DataFrame (multiple columns)

# Access rows
print(df.loc[0])         # First row
print(df.iloc[0:2])      # First two rows
```

### Common Operations Cheat Sheet
```python
df.head()               # First 5 rows
df.tail()               # Last 5 rows
df.describe()           # Statistics summary
df.info()               # Column types and memory
df.shape                # (rows, columns)
df.columns              # Column names
df['Col'].unique()      # Unique values
df['Col'].value_counts()  # Count occurrences
```

## Next Steps

- Build a dashboard using `Streamlit`
- Add data visualization with `matplotlib` or `plotly`
- Create scheduled reports using Task Scheduler (Windows) or cron (Linux)
- Integrate with Google Sheets API for live data
