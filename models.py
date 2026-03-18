class Expense:
    def __init__(self, date, category, amount, description, id=None):
        self.id = id
        self.date = date
        self.category = category
        self.amount = float(amount)
        self.description = description

    def __str__(self):
        return f"{self.date} - {self.category}: ₹{self.amount:.2f} ({self.description})"


class Budget:
    def __init__(self, amount):
        self.amount = float(amount)
        
    def is_exceeded(self, total_expenses):
        return total_expenses > self.amount
