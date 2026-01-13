from typing import List, Union, Optional

##################################################################################
# Instruction for Students:
# 1. จงเขียน Class Diagram เพื่อออกแบบ Class ต่างๆ ให้รองรับการทำงานของ Code ส่วนล่าง
# 2. จงเขียน Class Definition (Bank, User, Account, ATM_Card, ATM_machine, Transaction)
#    เพื่อให้สามารถรัน Function run_test() ได้โดยไม่เกิด Error
# 3. ห้ามแก้ไข Code ในส่วนของ create_bank_system() และ run_test() โดยเด็ดขาด
# 4. ต้องมีการ Validate ข้อมูลตามเงื่อนไขที่กำหนดในเอกสาร Lab (เช่น เงินไม่พอ, PIN ผิด)
#    และทำการ Raise Exception เมื่อเกิดข้อผิดพลาด
##################################################################################

# --- พื้นที่สำหรับเขียน Class ของนักศึกษา (เขียนต่อจากตรงนี้) ---

class Bank:
    FEE = 150

    def __init__(self, name):
        self.__name = name
        self.__user = []
        self.__atm_machine = []

    def add_user(self, user):
        self.__user.append(user)

    def add_atm_machine(self, atm_obj):
        self.__atm_machine.append(atm_obj)

    def search_account_from_atm(self, account_number):
        for user in self.__user:
            for account in user.get_account():
                if account.atm_card.get_card_number() == account_number:
                    return account

    def get_atm_by_id(self, atm_id):
        for atm in self.__atm_machine:
            if atm.get_atm_id() == atm_id:
                return atm

class User:
    def __init__(self, citizen_id, full_name):
        self.__citizen_id = citizen_id
        self.full_name = full_name
        self.__accout = []

    def get_account(self):
        return self.__accout
    
    def add_account(self, account):
        self.__accout.append(account)

class Account:
    def __init__(self, account_number, account_holder, balance):
        self.__account_number = account_number
        self.__account_holder = account_holder #keep user obj 
        self.__balance = balance 
        self.__transaction = []
        self.__atm_card = None #obj atm card
        self.__daily_limit = 40000

    def fee(self):
        self.__balance - Bank.FEE

    def reset_daily_limit(self):
        self.__daily_limit = 40000

    def get_daily_limit(self):
        return self.__daily_limit
    
    @property
    def atm_card(self):
        return self.__atm_card
    
    @property
    def account_no(self):
        return self.__account_number
    
    @property
    def amount(self):
        return self.__balance

    def deposit(self, atm_machine, amount, target_account = None, type = 'D'):
        if type == 'D':
            if not atm_machine.get_inserted_card() or atm_machine.get_inserted_card().get_account_number() != self.__account_number:
                raise Exception('--- you have to insert your card before Deposit ---')        
    
            atm_machine.add_cash(amount)
        
        if amount < 0:
            raise Exception("Deposit amount must be positive")

        self.__balance += amount
        self.__transaction.append(Transaction(atm_machine.get_atm_id(), amount, self.__balance, target_account, type))

    def withdraw(self, atm_machine, amount,  target_account = None, type = 'W'):        
        if not atm_machine.get_inserted_card() or atm_machine.get_inserted_card().get_account_number() != self.__account_number:
            raise Exception('--- you have to insert your card before Withdraw ---')        

        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
        
        if self.__daily_limit - amount < 0:
            raise Exception("Exceeds daily limit")
        else:
            self.__daily_limit -= amount

        if amount > self.__balance:
            raise Exception("Insufficient balance")

        if type == 'W' and atm_machine.get_cash_remaining() < amount:
            raise Exception("ATM has insufficient cash") 

        if type == 'W':
            atm_machine.remove_cash(amount)
        
        self.__balance -= amount
        self.__transaction.append(Transaction(atm_machine.get_atm_id(), amount, self.__balance, target_account, type))

    def transfer(self, atm_machine, amount, target_account):
        self.withdraw(atm_machine, amount, target_account.account_no, type= 'TW')
        target_account.deposit(atm_machine, amount, self.__account_number, type= 'TD')   

    def add_atm_card(self, atm_card):
        self.__atm_card = atm_card

    def print_transactions(self):
        if not self.__transaction:
            print("Does not have any transaction!")
        else:
            for trans in self.__transaction:
                print(trans.print())

class ATM_Card:
    def __init__(self, get_card_number, account_number, pin):
        self.__card_number = get_card_number
        self.__account_number = account_number
        self.__pin = pin 

    def get_card_number(self):
        return self.__card_number
    
    def get_account_number(self):
        return self.__account_number

    def check_pin(self, pin):
        return self.__pin == pin
        
class ATM_machine:
    def __init__(self, atm_id, cash_remaining):
        self.__atm_id = atm_id
        self.__cash_remaining = cash_remaining
        self.__inserted_card = None

    def remove_cash(self, amount):
        self.__cash_remaining -= amount

    def add_cash(self, amount):
        self.__cash_remaining += amount

    def get_cash_remaining(self):
        return self.__cash_remaining
    
    def get_atm_id(self):
        return self.__atm_id
    
    def get_inserted_card(self):
        return self.__inserted_card
    
    def insert_card(self, atm_card, pin):
        if atm_card.check_pin(pin):
            self.__inserted_card = atm_card
            return True
        else:
            return False
        
class Transaction:
    def __init__(self, atm_id, amount, balance, target_account, type):
        self.__atm_id = atm_id
        self.__amount = amount
        self.__balance = balance
        self.__type = type
        self.__target_account = target_account

    def print(self):
        suffix = f'{("-to-" if self.__type == "TW" else "-from-") + self.__target_account if self.__target_account else ''}'
        return f'{self.__type}-ATM:{self.__atm_id}-{self.__amount}-{self.__balance}{suffix}'
        
##################################################################################
# Test Case & Setup : ห้ามแก้ไข Code ส่วนนี้
# ใช้สำหรับตรวจสอบว่า Class ที่ออกแบบมาถูกต้องตาม Requirement หรือไม่
##################################################################################

def create_bank_system() -> Bank:
    print("--- Setting up Bank System ---")
    
    # 1. กำหนดชื่อธนาคาร
    scb = Bank("SCB")
    
    # 2. สร้าง User, Account, ATM_Card
    # Data format: CitizenID: [Name, AccountNo, ATM Card No, Balance]
    user_data = {
       '1-1101-12345-12-0': ['Harry Potter', '1000000001', '12345', 20000],
       '1-1101-12345-13-0': ['Hermione Jean Granger', '1000000002', '12346', 1000]
    }
    
    for citizen_id, detail in user_data.items():
        name, account_no, atm_no, amount = detail
        
        user_instance = User(citizen_id, name)
        user_account = Account(account_no, user_instance, amount)
        atm_card = ATM_Card(atm_no, account_no, '1234')
        
        user_account.add_atm_card(atm_card)
        user_instance.add_account(user_account)
        scb.add_user(user_instance)

    # 3. สร้างตู้ ATM
    scb.add_atm_machine(ATM_machine('1001', 1000000))
    scb.add_atm_machine(ATM_machine('1002', 200000))

    return scb

def run_test():
    scb = create_bank_system()
    
    atm_machine1 = scb.get_atm_by_id('1001')
    atm_machine2 = scb.get_atm_by_id('1002')
    
    harry_account = scb.search_account_from_atm('12345')
    hermione_account = scb.search_account_from_atm('12346')
    
    # ตรวจสอบว่าหา Account เจอหรือไม่
    if not harry_account or not hermione_account:
        print("Error: Could not find accounts. Check your search_account_from_atm method.")
        return

    harry_card = harry_account.atm_card
    
    print("\n--- Test Case #1 : Insert Card (Harry) ---")
    print(f"Harry's Account No : {harry_account.account_no}")

    if atm_machine1.insert_card(harry_card, "1234"):
        print("Success: ATM accepted valid card and PIN")
    else:
        print("Error: ATM rejected valid card")

    print("\n--- Test Case #2 : Deposit 1000 to Hermione ---")
    print(f"Before: {hermione_account.amount}")
    
    # /// add code 2 ///
    atm_machine2.insert_card(hermione_account.atm_card, '1234')

    try:
        hermione_account.deposit(atm_machine2, 1000)
        print(f"After: {hermione_account.amount}")
    except Exception as e:
        print(f"Error: {e}")

    print("\n--- Test Case #3 : Deposit -1 (Expect Error) ---")
    try:
        hermione_account.deposit(atm_machine2, -1)
        print("Error: Failed to catch negative deposit")
    except ValueError as e: # คาดหวัง ValueError หรือ Exception ที่เหมาะสม
        print(f"Pass: System correctly raised error -> {e}")
    except Exception as e:
        print(f"Pass: System raised error -> {e}")

    print("\n--- Test Case #4 : Withdraw 500 from Hermione ---")
    print(f"Before: {hermione_account.amount}")

    try:
        hermione_account.withdraw(atm_machine2, 500)
        print(f"After: {hermione_account.amount}")
    except Exception as e:
        print(f"Error: {e}")

    print("\n--- Test Case #5 : Withdraw Excess Balance (Expect Error) ---")
    try:
        hermione_account.withdraw(atm_machine2, 30000)
        print("Error: Failed to catch overdraft")
    except Exception as e:
        print(f"Pass: System correctly raised error -> {e}")

    print("\n--- Test Case #6 : Transfer 10000 from Harry to Hermione ---")
    print(f"Harry Before: {harry_account.amount}")
    print(f"Hermione Before: {hermione_account.amount}")

    # /// add code 6 ///
    # atm_machine2.insert_card(harry_card, "1234")

    try:
        harry_account.transfer(atm_machine1, 10000, hermione_account)
        print(f"Harry After: {harry_account.amount}")
        print(f"Hermione After: {hermione_account.amount}")
    except Exception as e:
        print(f"Error: {e}")

    print("\n--- Test Case #7 : Transaction History ---")

    print("Harry Transactions:")
    harry_account.print_transactions()
    print("Hermione Transactions:")
    hermione_account.print_transactions()

    print("\n--- Test Case #8 : Wrong PIN (Expect Error) ---")
    if not atm_machine1.insert_card(harry_card, "9999"):
        print("Pass: ATM correctly rejected wrong PIN")
    else:
        print("Error: ATM accepted wrong PIN")
        
    print("\n--- Test Case #9 : Exceed Daily Limit (Expect Error) ---")
    # Harry ถอนไปแล้ว 0, โอน 10000 (นับรวม) = ใช้ไป 10000
    # Limit = 40000. ลองถอนอีก 35000 (รวมเป็น 45000) ต้อง Error
    try:
        print("Attempting to withdraw 35,000 (Total daily: 45,000)...")
        harry_account.withdraw(atm_machine1, 35000)
        print("Error: Daily limit exceeded but not caught")
    except Exception as e:
        print(f"Pass: System correctly raised error -> {e}")

    print("\n--- Test Case #10 : ATM Insufficient Cash (Expect Error) ---")
 
    poor_atm = ATM_machine('9999', 100) 
    scb.add_atm_machine(poor_atm)
    try:
        print("Attempting to withdraw 500 from ATM with 100 THB...")
        harry_account.withdraw(poor_atm, 500)
        print("Error: ATM insufficient cash but not caught")
    except Exception as e:
        print(f"Pass: System correctly raised error -> {e}")

if __name__ == "__main__":
    run_test()