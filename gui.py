from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox
from database import Database
from models import Budget
from utils import export_to_csv, plot_expenses_by_category

class ExpenseApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Expense & Budget Management")
        self.root.geometry("800x600")
        
        self.db = Database()
        
        self.create_widgets()
        self.refresh_data()
        self.check_budget_alert()

    def create_widgets(self):
        # Top Frame for Entry
        entry_frame = ttk.LabelFrame(self.root, text="Add Expense")
        entry_frame.pack(fill="x", padx=10, pady=10)

        # Date
        ttk.Label(entry_frame, text="Date (YYYY-MM-DD):").grid(row=0, column=0, padx=5, pady=5)
        self.date_var = tk.StringVar(value=datetime.today().strftime('%Y-%m-%d'))
        ttk.Entry(entry_frame, textvariable=self.date_var).grid(row=0, column=1, padx=5, pady=5)

        # Category
        ttk.Label(entry_frame, text="Category:").grid(row=0, column=2, padx=5, pady=5)
        self.category_var = tk.StringVar()
        self.category_cb = ttk.Combobox(entry_frame, textvariable=self.category_var, values=["Food", "Transport", "Utilities", "Entertainment", "Other"])
        self.category_cb.grid(row=0, column=3, padx=5, pady=5)

        # Amount
        ttk.Label(entry_frame, text="Amount:").grid(row=1, column=0, padx=5, pady=5)
        self.amount_var = tk.StringVar()
        ttk.Entry(entry_frame, textvariable=self.amount_var).grid(row=1, column=1, padx=5, pady=5)

        # Description
        ttk.Label(entry_frame, text="Description:").grid(row=1, column=2, padx=5, pady=5)
        self.desc_var = tk.StringVar()
        ttk.Entry(entry_frame, textvariable=self.desc_var).grid(row=1, column=3, padx=5, pady=5)

        # Add Button
        ttk.Button(entry_frame, text="Add Expense", command=self.add_expense_action).grid(row=1, column=4, padx=5, pady=5)

        # Budget Frame
        budget_frame = ttk.LabelFrame(self.root, text="Budget Management")
        budget_frame.pack(fill="x", padx=10, pady=10)
        
        ttk.Label(budget_frame, text="Set Monthly Budget:").grid(row=0, column=0, padx=5, pady=5)
        self.budget_var = tk.StringVar(value=str(self.db.get_budget()))
        ttk.Entry(budget_frame, textvariable=self.budget_var).grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(budget_frame, text="Set Budget", command=self.set_budget_action).grid(row=0, column=2, padx=5, pady=5)
        
        self.budget_status_lbl = ttk.Label(budget_frame, text="Total Expenses: ₹0.00 / Budget: ₹0.00")
        self.budget_status_lbl.grid(row=0, column=3, padx=20, pady=5)

        # Filter & Action Frame
        action_frame = ttk.Frame(self.root)
        action_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Button(action_frame, text="Delete Selected", command=self.delete_expense_action).pack(side="left", padx=5)
        ttk.Button(action_frame, text="Export to CSV", command=self.export_csv_action).pack(side="left", padx=5)
        ttk.Button(action_frame, text="View Category Chart", command=self.show_chart_action).pack(side="left", padx=5)

        # Treeview for Displaying Expenses
        columns = ("ID", "Date", "Category", "Amount", "Description")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120 if col != "Description" else 250)
            
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

    def add_expense_action(self):
        date = self.date_var.get()
        category = self.category_var.get()
        amount_str = self.amount_var.get()
        desc = self.desc_var.get()

        if not date or not category or not amount_str:
            messagebox.showerror("Error", "Please fill required fields (Date, Category, Amount)")
            return

        try:
            amount = float(amount_str)
        except ValueError:
            messagebox.showerror("Error", "Amount must be a number")
            return

        self.db.add_expense(date, category, amount, desc)
        self.clear_entries()
        self.refresh_data()
        self.check_budget_alert()
        messagebox.showinfo("Success", "Expense added successfully!")

    def delete_expense_action(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select an expense to delete")
            return
            
        item = self.tree.item(selected[0])
        expense_id = item['values'][0]
        self.db.delete_expense(expense_id)
        self.refresh_data()
        self.check_budget_alert()

    def set_budget_action(self):
        try:
            budget_amt = float(self.budget_var.get())
            self.db.set_budget(budget_amt)
            self.refresh_data()
            self.check_budget_alert()
            messagebox.showinfo("Success", f"Budget set to ₹{budget_amt:.2f}")
        except ValueError:
            messagebox.showerror("Error", "Budget must be a number")

    def clear_entries(self):
        self.amount_var.set("")
        self.desc_var.set("")
        self.category_cb.set("")

    def refresh_data(self):
        # Clear tree
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # Add data to tree
        expenses = self.db.get_all_expenses()
        for exp in expenses:
            self.tree.insert("", "end", values=exp)
            
        # Update Budget label
        total_exp = self.db.get_total_expenses()
        budget_amt = self.db.get_budget()
        self.budget_status_lbl.config(text=f"Total Expenses: ₹{total_exp:.2f} / Budget: ₹{budget_amt:.2f}")

    def check_budget_alert(self):
        total_exp = self.db.get_total_expenses()
        budget_amt = self.db.get_budget()
        
        budget = Budget(budget_amt)
        if budget.amount > 0 and budget.is_exceeded(total_exp):
            messagebox.showwarning("Budget Alert", f"Warning: You have exceeded your monthly budget of ₹{budget.amount:.2f}!")

    def export_csv_action(self):
        expenses = self.db.get_all_expenses()
        export_to_csv(expenses)
        messagebox.showinfo("Export Successful", "Data exported to expenses_export.csv")
        
    def show_chart_action(self):
        cat_data = self.db.get_expenses_by_category()
        if not cat_data:
            messagebox.showinfo("Info", "No expense data to display")
            return
        plot_expenses_by_category(cat_data)
        
    def on_close(self):
        self.db.close()
        self.root.destroy()
