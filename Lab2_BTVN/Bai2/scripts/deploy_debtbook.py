from ape import accounts, project

def main():
    print("="*60)
    print("DEPLOYING DEBTBOOK CONTRACT")
    print("="*60)
    
    # Load account
    print("\nLoading account 'debtbook'...")
    owner = accounts.load("debtbook")
    
    print(f"Address: {owner.address}")
    balance_wei = owner.balance
    balance_eth = balance_wei / 10**18
    print(f"Balance: {balance_eth} ETH")
    
    # Deploy
    print("\nDeploying contract...")
    debt_book = owner.deploy(project.DebtBook)
    
    print("\n" + "="*60)
    print("CONTRACT DEPLOYED SUCCESSFULLY!")
    print("="*60)
    print(f"Contract Address: {debt_book.address}")
    print(f"Owner: {debt_book.getOwner()}")
    
    # Test: Thêm nợ 5 ETH
    print("\n" + "="*60)
    print("TESTING CONTRACT")
    print("="*60)
    
    test_debtor = "0x0000000000000000000000000000000000000001"
    debt_amount_eth = 5
    
    print(f"\nAdding debt: {debt_amount_eth} ETH for {test_debtor}")
    tx = debt_book.addDebt(test_debtor, debt_amount_eth, sender=owner)
    print(f"Transaction successful!")
    
    # Kiểm tra nợ bằng wei
    debt_wei = debt_book.getDebt(test_debtor)
    print(f"\nDebt (wei): {debt_wei}")
    
    # Kiểm tra nợ bằng ETH
    debt_eth = debt_book.getDebtInEth(test_debtor)
    print(f"Debt (ETH): {debt_eth}")
    
    # Thêm nợ lần 2: 3 ETH
    print(f"\nAdding more debt: 3 ETH")
    tx2 = debt_book.addDebt(test_debtor, 3, sender=owner)
    
    debt_eth_total = debt_book.getDebtInEth(test_debtor)
    print(f"Total Debt (ETH): {debt_eth_total}")
    
    print("\n" + "="*60)
    print("ALL DONE!")
    print("="*60)
    
    return debt_book