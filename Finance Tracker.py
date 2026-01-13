"""
Simple Personal Finance Tracker
Track income, expenses, and budget categories
"""

import json
import os
from datetime import datetime
from collections import defaultdict

class FinanceTracker:
    def __init__(self):
        self.data_file = "finance_data.json"
        self.categories = {
            'income': ['Salary', 'Freelance', 'Investment', 'Gift', 'Other'],
            'expense': ['Food', 'Transport', 'Entertainment', 'Bills', 'Shopping', 'Health', 'Education', 'Other']
        }
        self.data = self.load_data()
        self.current_month = datetime.now().strftime("%Y-%m")
    
    def load_data(self):
        """Load financial data from file"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    return json.load(f)
            except:
                return {'transactions': [], 'budgets': {}}
        return {'transactions': [], 'budgets': {}}
    
    def save_data(self):
        """Save data to file"""
        try:
            with open(self.data_file, 'w') as f:
                json.dump(self.data, f, indent=2)
            return True
        except:
            print("Error saving data!")
            return False
    
    def add_transaction(self):
        """Add income or expense transaction"""
        print("\n" + "="*40)
        print("ADD TRANSACTION")
        print("="*40)
        
        # Transaction type
        while True:
            print("\nTransaction Type:")
            print("1. Income")
            print("2. Expense")
            choice = input("Select (1-2): ").strip()
            
            if choice == '1':
                trans_type = 'income'
                type_name = 'Income'
                categories = self.categories['income']
                break
            elif choice == '2':
                trans_type = 'expense'
                type_name = 'Expense'
                categories = self.categories['expense']
                break
            else:
                print("Invalid choice!")
        
        # Select category
        print(f"\n{type_name} Categories:")
        for i, cat in enumerate(categories, 1):
            print(f"{i}. {cat}")
        
        while True:
            try:
                cat_choice = int(input(f"Select category (1-{len(categories)}): "))
                if 1 <= cat_choice <= len(categories):
                    category = categories[cat_choice-1]
                    break
                else:
                    print("Invalid selection!")
            except ValueError:
                print("Please enter a number!")
        
        # Get amount
        while True:
            try:
                amount = float(input("Amount: $"))
                if amount <= 0:
                    print("Amount must be positive!")
                    continue
                break
            except ValueError:
                print("Please enter a valid amount!")
        
        # Get description
        description = input("Description: ").strip()
        if not description:
            description = f"{type_name}: {category}"
        
        # Create transaction
        transaction = {
            'id': len(self.data['transactions']) + 1,
            'date': datetime.now().strftime("%Y-%m-%d %H:%M"),
            'type': trans_type,
            'category': category,
            'amount': amount,
            'description': description
        }
        
        self.data['transactions'].append(transaction)
        self.save_data()
        
        print(f"\n✅ {type_name} of ${amount:.2f} added successfully!")
    
    def set_budget(self):
        """Set monthly budget for expense categories"""
        print("\n" + "="*40)
        print("SET MONTHLY BUDGET")
        print("="*40)
        
        if self.current_month not in self.data['budgets']:
            self.data['budgets'][self.current_month] = {}
        
        categories = self.categories['expense']
        for i, cat in enumerate(categories, 1):
            print(f"{i}. {cat}")
        
        while True:
            try:
                cat_choice = int(input(f"\nSelect category (1-{len(categories)}): "))
                if 1 <= cat_choice <= len(categories):
                    category = categories[cat_choice-1]
                    break
                else:
                    print("Invalid selection!")
            except ValueError:
                print("Please enter a number!")
        
        while True:
            try:
                budget = float(input(f"Monthly budget for {category}: $"))
                if budget < 0:
                    print("Budget cannot be negative!")
                    continue
                break
            except ValueError:
                print("Please enter a valid amount!")
        
        self.data['budgets'][self.current_month][category] = budget
        self.save_data()
        
        print(f"\n✅ Budget for {category} set to ${budget:.2f}")
    
    def view_summary(self):
        """View financial summary for current month"""
        print("\n" + "="*60)
        print(f"FINANCIAL SUMMARY - {self.current_month}")
        print("="*60)
        
        current_transactions = [
            t for t in self.data['transactions']
            if t['date'].startswith(self.current_month)
        ]
        
        if not current_transactions:
            print("No transactions this month.")
            return
        
        # Calculate totals
        total_income = sum(t['amount'] for t in current_transactions if t['type'] == 'income')
        total_expense = sum(t['amount'] for t in current_transactions if t['type'] == 'expense')
        balance = total_income - total_expense
        
        print(f"\n💰 Total Income:  ${total_income:10.2f}")
        print(f"💸 Total Expense: ${total_expense:10.2f}")
        print(f"📊 Balance:       ${balance:10.2f}")
        
        if balance > 0:
            print("   ✅ You're within budget!")
        else:
            print("   ⚠️  You're overspending!")
        
        # Show expense by category
        print("\n📈 Expenses by Category:")
        print("-"*30)
        
        expense_by_category = defaultdict(float)
        for t in current_transactions:
            if t['type'] == 'expense':
                expense_by_category[t['category']] += t['amount']
        
        for category, amount in sorted(expense_by_category.items()):
            budget = self.data['budgets'].get(self.current_month, {}).get(category, 0)
            
            if budget > 0:
                percentage = (amount / budget) * 100
                budget_status = f"({percentage:.1f}% of ${budget:.2f} budget)"
                if percentage > 100:
                    budget_status = f"⚠️ OVER BUDGET! {budget_status}"
            else:
                budget_status = "(no budget set)"
            
            print(f"{category:15} ${amount:8.2f} {budget_status}")
    
    def view_transactions(self):
        """View all transactions"""
        print("\n" + "="*70)
        print("ALL TRANSACTIONS")
        print("="*70)
        
        if not self.data['transactions']:
            print("No transactions yet.")
            return
        
        print(f"{'Date':20} {'Type':10} {'Category':15} {'Amount':10} {'Description'}")
        print("-"*70)
        
        for t in sorted(self.data['transactions'], 
                       key=lambda x: x['date'], 
                       reverse=True)[:20]:  # Show last 20
            date = t['date'][:16]  # Trim seconds
            trans_type = "💰 Income" if t['type'] == 'income' else "💸 Expense"
            amount = f"${t['amount']:.2f}"
            print(f"{date:20} {trans_type:10} {t['category']:15} {amount:10} {t['description']}")
    
    def main_menu(self):
        """Display main menu"""
        while True:
            print("\n" + "="*40)
            print("PERSONAL FINANCE TRACKER")
            print("="*40)
            print(f"Current Month: {self.current_month}")
            print("\n1. Add Transaction")
            print("2. Set Monthly Budget")
            print("3. View Monthly Summary")
            print("4. View All Transactions")
            print("5. Exit")
            print("="*40)
            
            choice = input("\nSelect option (1-5): ").strip()
            
            if choice == '1':
                self.add_transaction()
            elif choice == '2':
                self.set_budget()
            elif choice == '3':
                self.view_summary()
            elif choice == '4':
                self.view_transactions()
            elif choice == '5':
                print("\nGoodbye! Keep tracking your finances! 💰")
                break
            else:
                print("Invalid option! Please choose 1-5")

def main():
    """Main function to run finance tracker"""
    tracker = FinanceTracker()
    tracker.main_menu()

if __name__ == "__main__":
    main()