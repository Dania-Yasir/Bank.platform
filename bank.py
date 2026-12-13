class Bank:

    users={}
    def __init__(self,username,password):
        self.username=username
        self.password=password
        self.balance=0
    def register(self):
        if self.username in Bank.users:
            print("Username already exists. Please choose a different username.")
        else:
            Bank.users[self.username]=self
            print("Registration successful.")
    def login(self):
        if self.username in Bank.users and Bank.users[self.username].password==self.password:
            print("Login successful.")
            Bank.users[self.username].account_menu()
        else:
            print("Invalid username or password.")
    def show_balance(self):
        print(f"Your current balance is: {self.balance}")
    def deposit(self,amount):
        if amount<=0:
            print("Invalid operation")
        else:
            self.balance+=amount
            print(f"Deposit of {amount} successful.")
    def withdraw(self,amount):
        if amount<=0 or amount>self.balance:
            print("Invalid operation")
        else:
            self.balance-=amount
            print(f"Withdrawal of {amount} successful.")
    def account_menu(self):
        while True:
            choice=input("balance / deposit / withdraw / logout: ")
            if choice=="balance":
                self.show_balance()
            elif choice=="deposit":
                self.deposit(int(input("Amount: ")))
            elif choice=="withdraw":
                self.withdraw(int(input("Amount: ")))
            elif choice=="logout":
                break
    @staticmethod
    def main_menu():
        while True:
            choice=input("register / login / exit: ")
            if choice=="exit":
                break
            elif choice=="register" or choice=="login":
                username=input("Username: ")
                password=input("Password: ")
                user=Bank(username,password)
                if choice=="register":
                    user.register()
                else:
                    user.login()
Bank.main_menu()
