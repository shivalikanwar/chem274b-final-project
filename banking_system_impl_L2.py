from banking_system import BankingSystem


class BankingSystemImpl(BankingSystem):

    def __init__(self):
        self.accounts: dict[str, int] = {}
        self.outgoing: dict[str, int] = {}   #added line

    def create_account(self, timestamp: int, account_id: str) -> bool:
        """
        Should create a new account with the given identifier if it
        doesn't already exist.
        Returns `True` if the account was successfully created or
        `False` if an account with `account_id` already exists.
        """        
        if account_id in self.accounts:
            return False
        self.accounts[account_id] = 0
        self.outgoing[account_id] = 0     #added line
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
        if account_id not in self.accounts:
            return None
        self.accounts[account_id] += amount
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
        if (
            source_account_id not in self.accounts
            or target_account_id not in self.accounts
            or source_account_id == target_account_id
            or self.accounts[source_account_id] < amount
        ):
            return None

        self.accounts[source_account_id] -= amount
        self.accounts[target_account_id] += amount
        self.outgoing[source_account_id] += amount     #added line
        return self.accounts[source_account_id]
    
    def top_spenders(self, timestamp: int, n: int) -> list[str]:
        """
        return the identifiers of the top n accounts with the
        highest outgoing transactions
        """
        account_ids = sorted(self.outgoing)                          #sort account ids in alphabetical order
    
        account_ids.sort(key=self.outgoing.get, reverse=True)        #sort by transaction amount in descending order
        
        identifiers = []
        
        for account in account_ids[:n]:                             #account_ids[:n] returns all the identifiers if less than n accounts exist
            transaction_amount = self.outgoing[account]             #retrieve the amount for each account id
            identifiers.append(f'{account}({transaction_amount})')
            
        return identifiers
    
    