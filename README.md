# ExpenseEase

A desktop app for tracking daily expenses. I built it with Tkinter since I wanted something I could just double-click and use, no browser needed.

## What it does
- Add, edit and delete expenses (date, category, amount, note)
- Monthly budget with an overspend warning
- Pie/bar charts of spending by category
- Monthly report exported as CSV
- Attach receipts or photos to any expense

## How to run
```bash
pip install -r requirements.txt
python expenseease.py
```
Your data is stored locally in expenses.csv, budget.txt and the attachments/ folder (all created automatically, none of them are committed).

## Tech
Python, Tkinter, pandas, matplotlib
