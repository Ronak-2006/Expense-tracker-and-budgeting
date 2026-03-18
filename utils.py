import csv
import matplotlib.pyplot as plt

def export_to_csv(expenses, filename="expenses_export.csv"):
    with open(filename, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(["ID", "Date", "Category", "Amount", "Description"])
        for exp in expenses:
            writer.writerow(exp)

def plot_expenses_by_category(category_data):
    if not category_data:
        return
    
    categories = [row[0] for row in category_data]
    amounts = [row[1] for row in category_data]

    plt.figure(figsize=(8, 6))
    plt.pie(amounts, labels=categories, autopct='%1.1f%%', startangle=140)
    plt.title("Expenses by Category")
    plt.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.
    plt.show()
