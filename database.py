import sqlite3

class Database:
    def __init__(self, db_name="expenses.db"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_tables()

    def create_tables(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL,
                description TEXT
            )
        ''')
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS budget (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL NOT NULL
            )
        ''')
        self.conn.commit()

    def add_expense(self, date, category, amount, description):
        self.cursor.execute(
            "INSERT INTO expenses (date, category, amount, description) VALUES (?, ?, ?, ?)",
            (date, category, amount, description)
        )
        self.conn.commit()
    
    def get_all_expenses(self):
        self.cursor.execute("SELECT * FROM expenses ORDER BY date DESC")
        return self.cursor.fetchall()

    def delete_expense(self, expense_id):
        self.cursor.execute("DELETE FROM expenses WHERE id=?", (expense_id,))
        self.conn.commit()

    def set_budget(self, amount):
        self.cursor.execute("DELETE FROM budget")
        self.cursor.execute("INSERT INTO budget (amount) VALUES (?)", (amount,))
        self.conn.commit()

    def get_budget(self):
        self.cursor.execute("SELECT amount FROM budget")
        result = self.cursor.fetchone()
        return result[0] if result else 0.0

    def get_total_expenses(self):
        self.cursor.execute("SELECT SUM(amount) FROM expenses")
        result = self.cursor.fetchone()
        return result[0] if result and result[0] else 0.0
        
    def get_expenses_by_category(self):
        self.cursor.execute("SELECT category, SUM(amount) FROM expenses GROUP BY category")
        return self.cursor.fetchall()

    def close(self):
        self.conn.close()
