import json
from fastmcp import FastMCP
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "expenses.db")
CATERGORIES_PATH = os.path.join(os.path.dirname(__file__), "categories.json")

mcp = FastMCP(name="Expense Tracker")

def init_db():
    """Initialize the SQLite database and create the expenses table if it doesn't exist."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            subcategory TEXT DEFAULT '',
            note TEXT DEFAULT ''
        )
    ''')
        
init_db()

@mcp.tool
def add_expense(date: str, amount: float, category: str, subcategory: str = "", note: str = "") -> dict:
    """Add a new expense to the database."""
    with sqlite3.connect(DB_PATH) as conn:
        curr = conn.execute('''
        INSERT INTO expenses (date, amount, category, subcategory, note)
        VALUES (?, ?, ?, ?, ?)
    ''', (date, amount, category, subcategory, note))
        
        return {"status": "ok", 
                "id": curr.lastrowid}

@mcp.tool
def list_expenses(start_date: str = "", end_date: str = "") -> list[dict]:
    """List all the expenses, optionally filtered by date range."""
    with sqlite3.connect(DB_PATH) as conn:
        curr = conn.execute('''
            SELECT id, date, amount, category, subcategory, note
            FROM expenses
            WHERE date between ? AND ?
            ORDER BY id ASC
        ''', (start_date, end_date))
        cols = [description[0] for description in curr.description]
        return [dict(zip(cols, row)) for row in curr.fetchall()]

@mcp.tool
def summarize_expenses(start_date, end_date, catergory=None):
    """Summarize expenses over a date range, optionally filtered by category."""
    with sqlite3.connect(DB_PATH) as conn:
        if catergory:
            curr = conn.execute('''
                SELECT category, SUM(amount) as total_amount
                FROM expenses
                WHERE date between ? AND ? AND category = ?
                GROUP BY category
            ''', (start_date, end_date, catergory))
        else:
            curr = conn.execute('''
                SELECT category, SUM(amount) as total_amount
                FROM expenses
                WHERE date between ? AND ?
                GROUP BY category
            ''', (start_date, end_date))
        
        cols = [description[0] for description in curr.description]
        return [dict(zip(cols, row)) for row in curr.fetchall()]


@mcp.resource("expense://catergories", mime_type="application/json")
def categories():
    with open(CATERGORIES_PATH, "r") as f:
        return json.load(f)

@mcp.resource("info://server")
def server_info():
    return json.dumps({
        "name": "Expense Tracker",
        "version": "1.0.0",
        "description": "A simple expense tracking application using FastMCP and SQLite.",
        "tools": ["add_expense", "list_expenses", "summarize_expenses"],
        "authors": ["Arbaz Khan Shehzad"],
    })
    
if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0", port=7172)