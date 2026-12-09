from banking_system import BankingSystem
from collections import deque



class BankingSystemImpl(BankingSystem):

    def __init__(self):
        self.accounts: dict[str, int] = {}
        self.outgoing: dict[str, int] = {}
        self.payments = {}
        self.payment_count: int = 0
        self.pending_cashback = deque()
        self.history = {}

    
    def _record(self, account_id: str, time: int):
        if account_id not in self.history:
            self.history[account_id] = []
        self.history[account_id].append((time, self.accounts[account_id]))
        
    def _process_cashback(self, timestamp: int) -> None:
        """
        Process cashback refunds that are due at or before
        the given timestamp and update the payment status.
        """
        while self.pending_cashback and self.pending_cashback[0][0] <= timestamp:
            due_time, payment_id = self.pending_cashback.popleft()
            payment = self.payments[payment_id]

            account_id = payment["account_id"]
            self.accounts[account_id] += payment["cashback"]
            payment["status"] = "CASHBACK_RECEIVED"
            self._record(account_id, due_time)

    def create_account(self, timestamp: int, account_id: str) -> bool:
        """
        Should create a new account with the given identifier if it
        doesn't already exist.
        Returns `True` if the account was successfully created or
        `False` if an account with `account_id` already exists.
        """        
        
        self._process_cashback(timestamp)

        if account_id in self.accounts:
            return False
        self.accounts[account_id] = 0
        self.outgoing[account_id] = 0
        self._record(account_id, timestamp)
        return True

    def deposit(self, timestamp: int, account_id: str, amount: int) -> int | None:
        """
        Should deposit the given `amount` of money to the specified
        account `account_id`.
        Returns the balance of the account after the operation has
        been processed.
        If the specified account doesn't exist, should return
        `None`.
        """ 
        self._process_cashback(timestamp)

        if account_id not in self.accounts:
            return None
        self.accounts[account_id] += amount
        self._record(account_id, timestamp)
        return self.accounts[account_id]

    def transfer(self, timestamp: int, source_account_id: str, target_account_id: str, amount: int) -> int | None:
        """
        Should transfer the given amount of money from account
        `source_account_id` to account `target_account_id`.
        Returns the balance of `source_account_id` if the transfer
        was successful or `None` otherwise.
          * Returns `None` if `source_account_id` or
          `target_account_id` doesn't exist.
          * Returns `None` if `source_account_id` and
          `target_account_id` are the same.
          * Returns `None` if account `source_account_id` has
          insufficient funds to perform the transfer.
        """   
        self._process_cashback(timestamp)

        if (
            source_account_id not in self.accounts
            or target_account_id not in self.accounts
            or source_account_id == target_account_id
            or self.accounts[source_account_id] < amount
        ):
            return None

        self.accounts[source_account_id] -= amount
        self.accounts[target_account_id] += amount
        self.outgoing[source_account_id] += amount
        self._record(source_account_id, timestamp)
        self._record(target_account_id, timestamp)
        return self.accounts[source_account_id]

    
    def top_spenders(self, timestamp: int, n: int) -> list[str]:
        """
        return the identifiers of the top n accounts with the
        highest outgoing transactions
        """
        self._process_cashback(timestamp)

        account_ids = sorted(self.outgoing)  # sort account ids in alphabetical order
        account_ids.sort(key=self.outgoing.get, reverse=True)  # sort by transaction amount in descending order

        identifiers = []

        for account in account_ids[:n]:  # returns all identifiers if less than n accounts exist
            transaction_amount = self.outgoing[account]
            identifiers.append(f'{account}({transaction_amount})')

        return identifiers

    
    def pay(self, timestamp: int, account_id: str, amount: int) -> str | None:
        """
        Should withdraw the given amount from the specified account
        and schedule a 2% cashback refund after 24 hours.
        Returns a unique payment identifier if successful or
        `None` if the account doesn't exist or has insufficient funds.
        """
        self._process_cashback(timestamp)

        if account_id not in self.accounts:
            return None

        if self.accounts[account_id] < amount:
            return None

        self.accounts[account_id] -= amount
        self.outgoing[account_id] += amount

        self.payment_count += 1
        payment_id = f'payment{self.payment_count}'

        cashback = amount * 2 // 100
        due_time = timestamp + 86400000

        self.payments[payment_id] = {
            "account_id": account_id,
            "cashback": cashback,
            "status": "IN_PROGRESS"
        }

        self.pending_cashback.append((due_time, payment_id))
        self._record(account_id, timestamp)
        return payment_id


    
    def get_payment_status(self, timestamp: int, account_id: str, payment: str) -> str | None:
        """
        Should return the current status of the given payment.
        Returns `None` if the account or payment doesn't exist,
        or if the payment belongs to a different account.
        Returns "IN_PROGRESS" or "CASHBACK_RECEIVED".
        """
        self._process_cashback(timestamp)

        if account_id not in self.accounts:
            return None

        if payment not in self.payments:
            return None

        record = self.payments[payment]

        if record["account_id"] != account_id:
            return None

        return record["status"]
    
    def merge_accounts(self, timestamp: int, account_id_1: str, account_id_2: str) -> bool:
        """
        Should merge `account_id_2` into the `account_id_1`.
        Returns `True` if accounts were successfully merged, or
        `False` otherwise.
        """
        self._process_cashback(timestamp)
        
        if account_id_1 == account_id_2:
            return False
        
        if account_id_1 not in self.accounts or account_id_2 not in self.accounts:
            return False
        
        self.accounts[account_id_1] += self.accounts[account_id_2]
        self.outgoing[account_id_1] += self.outgoing[account_id_2]
        
        for payment in self.payments.values():
            if payment["account_id"] == account_id_2:
                payment["account_id"] = account_id_1
        
        self._record(account_id_1, timestamp)
        self.history[account_id_2].append((timestamp, None))
        del self.accounts[account_id_2]
        del self.outgoing[account_id_2]
        
        return True

    def get_balance(self, timestamp: int, account_id: str, time_at: int) -> int | None:
        """
        Should return the total amount of money in the account
        `account_id` at the given timestamp `time_at`.
        """
        self._process_cashback(timestamp)
        balance = None
        
        for time, entry_balance in self.history.get(account_id, []):
            if time <= time_at:
                balance = entry_balance
        
        return balance