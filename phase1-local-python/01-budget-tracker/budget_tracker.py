#!/usr/bin/env python3
"""
Budget Tracker - A command-line tool to track expenses
Demonstrates: File I/O, JSON handling, data persistence
"""

import json
import os
from datetime import datetime
from typing import List, Dict

DATA_FILE = "budget.json"


def load_data() -> List[Dict]:
    """Load expenses from JSON file. Create file if it doesn't exist."""
    if not os.path.exists(DATA_FILE):
        return []

    try:
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    except json.JSONDecodeError:
        print(f"Warning: {DATA_FILE} is corrupted. Starting fresh.")
        return []


def save_data(expenses: List[Dict]) -> None:
    """Save expenses to JSON file."""
    with open(DATA_FILE, 'w') as f:
        json.dump(expenses, f, indent=2)
    print(f"✓ Data saved to {DATA_FILE}")


def add_expense(amount: float, category: str, description: str = "") -> None:
    """Add a new expense to the tracker."""
    expenses = load_data()

    expense = {
        "id": len(expenses) + 1,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "amount": amount,
        "category": category,
        "description": description
    }

    expenses.append(expense)
    save_data(expenses)
    print(f"✓ Added: ${amount:.2f} - {category}")


def view_all_expenses() -> None:
    """Display all expenses."""
    expenses = load_data()

    if not expenses:
        print("No expenses recorded yet.")
        return

    print("\n" + "="*70)
    print(f"{'ID':<5} {'Date':<20} {'Category':<15} {'Amount':>10} {'Description'}")
    print("="*70)

    total = 0
    for exp in expenses:
        print(f"{exp['id']:<5} {exp['date']:<20} {exp['category']:<15} "
              f"${exp['amount']:>8.2f} {exp.get('description', '')}")
        total += exp['amount']

    print("="*70)
    print(f"{'TOTAL':>52} ${total:>8.2f}")
    print("="*70 + "\n")


def view_by_category() -> None:
    """Display expenses grouped by category."""
    expenses = load_data()

    if not expenses:
        print("No expenses recorded yet.")
        return

    # Group by category
    categories = {}
    for exp in expenses:
        cat = exp['category']
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(exp['amount'])

    print("\n" + "="*50)
    print("EXPENSES BY CATEGORY")
    print("="*50)

    grand_total = 0
    for category, amounts in sorted(categories.items()):
        total = sum(amounts)
        count = len(amounts)
        avg = total / count
        grand_total += total

        print(f"{category:<20} ${total:>10.2f} ({count} items, avg: ${avg:.2f})")

    print("="*50)
    print(f"{'GRAND TOTAL':<20} ${grand_total:>10.2f}")
    print("="*50 + "\n")


def delete_expense(expense_id: int) -> None:
    """Delete an expense by ID."""
    expenses = load_data()

    # Find and remove expense
    original_length = len(expenses)
    expenses = [exp for exp in expenses if exp['id'] != expense_id]

    if len(expenses) == original_length:
        print(f"✗ No expense found with ID {expense_id}")
        return

    save_data(expenses)
    print(f"✓ Deleted expense ID {expense_id}")


def main():
    """Main menu loop."""
    while True:
        print("\n" + "="*50)
        print("BUDGET TRACKER")
        print("="*50)
        print("1. Add Expense")
        print("2. View All Expenses")
        print("3. View by Category")
        print("4. Delete Expense")
        print("5. Exit")
        print("="*50)

        choice = input("Choose an option (1-5): ").strip()

        if choice == '1':
            try:
                amount = float(input("Enter amount: $"))
                category = input("Enter category (e.g., Food, Gas, Entertainment): ").strip()
                description = input("Enter description (optional): ").strip()
                add_expense(amount, category, description)
            except ValueError:
                print("✗ Invalid amount. Please enter a number.")

        elif choice == '2':
            view_all_expenses()

        elif choice == '3':
            view_by_category()

        elif choice == '4':
            try:
                expense_id = int(input("Enter expense ID to delete: "))
                delete_expense(expense_id)
            except ValueError:
                print("✗ Invalid ID. Please enter a number.")

        elif choice == '5':
            print("Goodbye!")
            break

        else:
            print("✗ Invalid choice. Please choose 1-5.")


if __name__ == "__main__":
    main()
