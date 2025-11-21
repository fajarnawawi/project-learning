#!/usr/bin/env python3
"""
CSV Report Bot - Analyze CSV/Excel data and generate reports
Demonstrates: Data analysis with pandas, file generation, date handling
"""

import pandas as pd
import os
from datetime import datetime
from pathlib import Path

DATA_FOLDER = "data"
REPORTS_FOLDER = "reports"


def ensure_folders():
    """Create necessary folders if they don't exist."""
    os.makedirs(DATA_FOLDER, exist_ok=True)
    os.makedirs(REPORTS_FOLDER, exist_ok=True)


def create_sample_data():
    """Create a sample CSV file for testing."""
    sample_file = os.path.join(DATA_FOLDER, "sales_data.csv")

    if os.path.exists(sample_file):
        print(f"Sample file already exists: {sample_file}")
        return

    # Create sample sales data
    data = {
        "Date": [
            "2025-11-01", "2025-11-02", "2025-11-03", "2025-11-04", "2025-11-05",
            "2025-11-06", "2025-11-07", "2025-11-08", "2025-11-09", "2025-11-10"
        ],
        "Product": [
            "Laptop", "Mouse", "Keyboard", "Laptop", "Monitor",
            "Mouse", "Laptop", "Keyboard", "Monitor", "Mouse"
        ],
        "Sales": [1200, 25, 75, 1200, 300, 25, 1200, 75, 300, 25],
        "Quantity": [1, 2, 1, 1, 1, 3, 1, 2, 1, 1],
        "Region": [
            "North", "South", "East", "West", "North",
            "South", "East", "West", "North", "South"
        ]
    }

    df = pd.DataFrame(data)
    df.to_csv(sample_file, index=False)
    print(f"✓ Created sample file: {sample_file}")


def load_csv(file_path: str) -> pd.DataFrame:
    """Load CSV or Excel file into a pandas DataFrame."""
    try:
        # Auto-detect file type by extension
        if file_path.endswith('.csv'):
            df = pd.read_csv(file_path)
        elif file_path.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(file_path)
        else:
            raise ValueError("Unsupported file format. Use .csv, .xlsx, or .xls")

        print(f"✓ Loaded {len(df)} rows from {file_path}")
        return df

    except FileNotFoundError:
        print(f"✗ Error: File not found: {file_path}")
        return None
    except Exception as e:
        print(f"✗ Error loading file: {e}")
        return None


def analyze_data(df: pd.DataFrame) -> dict:
    """Perform comprehensive analysis on the DataFrame."""
    analysis = {}

    # Basic statistics
    analysis["total_rows"] = len(df)
    analysis["columns"] = list(df.columns)

    # Sales analysis (if Sales column exists)
    if "Sales" in df.columns:
        analysis["total_sales"] = df["Sales"].sum()
        analysis["average_sales"] = df["Sales"].mean()
        analysis["max_sales"] = df["Sales"].max()
        analysis["min_sales"] = df["Sales"].min()

    # Product analysis (if Product column exists)
    if "Product" in df.columns:
        analysis["sales_by_product"] = df.groupby("Product")["Sales"].sum().to_dict()
        analysis["quantity_by_product"] = df.groupby("Product")["Quantity"].sum().to_dict()

    # Region analysis (if Region column exists)
    if "Region" in df.columns:
        analysis["sales_by_region"] = df.groupby("Region")["Sales"].sum().to_dict()

    # Date analysis (if Date column exists)
    if "Date" in df.columns:
        try:
            df["Date"] = pd.to_datetime(df["Date"])
            analysis["date_range"] = f"{df['Date'].min()} to {df['Date'].max()}"
            analysis["daily_sales"] = df.groupby("Date")["Sales"].sum().to_dict()
        except:
            pass

    return analysis


def generate_report(analysis: dict, output_file: str) -> None:
    """Generate a formatted text report."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    report = []
    report.append("=" * 80)
    report.append(f"SALES REPORT - Generated: {timestamp}")
    report.append("=" * 80)
    report.append("")

    # Overview
    report.append("OVERVIEW")
    report.append("-" * 80)
    report.append(f"Total Records: {analysis.get('total_rows', 'N/A')}")
    report.append(f"Columns: {', '.join(analysis.get('columns', []))}")
    if "date_range" in analysis:
        report.append(f"Date Range: {analysis['date_range']}")
    report.append("")

    # Sales Summary
    if "total_sales" in analysis:
        report.append("SALES SUMMARY")
        report.append("-" * 80)
        report.append(f"Total Sales:    ${analysis['total_sales']:>12,.2f}")
        report.append(f"Average Sales:  ${analysis['average_sales']:>12,.2f}")
        report.append(f"Maximum Sale:   ${analysis['max_sales']:>12,.2f}")
        report.append(f"Minimum Sale:   ${analysis['min_sales']:>12,.2f}")
        report.append("")

    # Sales by Product
    if "sales_by_product" in analysis:
        report.append("SALES BY PRODUCT")
        report.append("-" * 80)
        for product, sales in sorted(analysis['sales_by_product'].items(),
                                     key=lambda x: x[1], reverse=True):
            quantity = analysis.get('quantity_by_product', {}).get(product, 0)
            report.append(f"{product:<20} ${sales:>12,.2f}  (Qty: {quantity})")
        report.append("")

    # Sales by Region
    if "sales_by_region" in analysis:
        report.append("SALES BY REGION")
        report.append("-" * 80)
        for region, sales in sorted(analysis['sales_by_region'].items(),
                                    key=lambda x: x[1], reverse=True):
            report.append(f"{region:<20} ${sales:>12,.2f}")
        report.append("")

    report.append("=" * 80)
    report.append("END OF REPORT")
    report.append("=" * 80)

    # Write to file
    with open(output_file, 'w') as f:
        f.write("\n".join(report))

    print(f"✓ Report saved to: {output_file}")

    # Also print to console
    print("\n" + "\n".join(report))


def main():
    """Main menu loop."""
    ensure_folders()

    print("=" * 80)
    print("CSV REPORT BOT - Data Analysis Tool")
    print("=" * 80)

    while True:
        print("\n1. Create Sample Data")
        print("2. Analyze CSV File")
        print("3. List Available Files")
        print("4. Exit")

        choice = input("\nChoose an option (1-4): ").strip()

        if choice == '1':
            create_sample_data()

        elif choice == '2':
            # List available CSV files
            csv_files = [f for f in os.listdir(DATA_FOLDER)
                        if f.endswith(('.csv', '.xlsx', '.xls'))]

            if not csv_files:
                print("✗ No data files found in 'data/' folder.")
                print("  Create sample data first (option 1) or add your own CSV/Excel files.")
                continue

            print("\nAvailable files:")
            for i, file in enumerate(csv_files, 1):
                print(f"{i}. {file}")

            try:
                file_idx = int(input("\nChoose a file number: ")) - 1
                if 0 <= file_idx < len(csv_files):
                    file_path = os.path.join(DATA_FOLDER, csv_files[file_idx])

                    # Load and analyze
                    df = load_csv(file_path)
                    if df is not None:
                        analysis = analyze_data(df)

                        # Generate report with timestamp
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        report_name = f"report_{timestamp}.txt"
                        report_path = os.path.join(REPORTS_FOLDER, report_name)

                        generate_report(analysis, report_path)
                else:
                    print("✗ Invalid file number.")
            except ValueError:
                print("✗ Please enter a valid number.")

        elif choice == '3':
            # List files in both folders
            print("\nDATA FILES:")
            data_files = os.listdir(DATA_FOLDER) if os.path.exists(DATA_FOLDER) else []
            if data_files:
                for file in data_files:
                    print(f"  - data/{file}")
            else:
                print("  (empty)")

            print("\nGENERATED REPORTS:")
            report_files = os.listdir(REPORTS_FOLDER) if os.path.exists(REPORTS_FOLDER) else []
            if report_files:
                for file in sorted(report_files, reverse=True)[:5]:  # Show latest 5
                    print(f"  - reports/{file}")
            else:
                print("  (empty)")

        elif choice == '4':
            print("Goodbye!")
            break

        else:
            print("✗ Invalid choice. Please choose 1-4.")


if __name__ == "__main__":
    main()
