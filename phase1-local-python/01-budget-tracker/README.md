# Project 1: Budget Tracker

## Overview
A command-line budget tracker that stores expenses in a JSON file, demonstrating data persistence and file handling.

## What You'll Learn
- **File I/O**: Reading and writing JSON files
- **Data Structures**: Working with lists and dictionaries
- **Error Handling**: Gracefully handling missing/corrupted files
- **Data Persistence**: Ensuring data survives program restarts

## The Hard Part
**Challenge**: Ensuring data isn't lost when the program closes.

**Solution**: We use `load_data()` at the start of every operation and `save_data()` after every modification. The JSON file acts as our "database."

## Setup

```bash
cd phase1-local-python/01-budget-tracker
python budget_tracker.py
```

No dependencies required! Uses only Python standard library.

## Usage

### Adding an Expense
```
Choose option 1
Enter amount: 45.50
Enter category: Food
Enter description: Grocery shopping
```

### Viewing All Expenses
```
Choose option 2
```

### View by Category (Challenge Feature)
```
Choose option 3
```

This groups all expenses by category and shows totals, counts, and averages.

## How It Works

### Data Structure
```json
[
  {
    "id": 1,
    "date": "2025-11-21 10:30:00",
    "amount": 45.50,
    "category": "Food",
    "description": "Grocery shopping"
  }
]
```

### Key Functions

1. **`load_data()`**: Reads `budget.json`, returns empty list if file doesn't exist
2. **`save_data(expenses)`**: Writes the entire expense list back to JSON
3. **`add_expense()`**: Appends new expense and saves
4. **`view_by_category()`**: Groups expenses using a dictionary accumulator

## Challenges to Try

1. **Add Budget Limits**: Set monthly limits per category and warn when exceeded
2. **Date Filtering**: Add option to view expenses for a specific month
3. **Export to CSV**: Add function to export data to Excel-friendly format
4. **Data Validation**: Prevent negative amounts or empty categories
5. **Search Function**: Search expenses by description keyword

## Common Pitfalls

1. **Forgetting to save**: Always call `save_data()` after modifying the list
2. **JSON corruption**: If you manually edit `budget.json`, ensure valid JSON syntax
3. **Float precision**: Use `:.2f` formatting for currency display

## Next Steps

Once comfortable with this project:
- Add a graphical interface using `tkinter`
- Connect to a real database (SQLite)
- Build a web version using Flask
