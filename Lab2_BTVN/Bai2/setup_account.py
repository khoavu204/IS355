from web3 import Web3
from eth_account import Account
import json

print("="*60)
print("SETUP ACCOUNTS FOR DEBTBOOK")
print("="*60)

# Kết nối Geth
w3 = Web3(Web3.HTTPProvider('http://127.0.0.1:8545'))

if not w3.is_connected():
    print("Cannot connect to Geth!")
    print("Make sure Geth is running on http://127.0.0.1:8545")
    exit()

print("Connected to Geth\n")

# Kiểm tra accounts có sẵn
accounts = w3.eth.accounts
print(f"Existing accounts: {len(accounts)}")
for i, acc in enumerate(accounts):
    balance = w3.eth.get_balance(acc)
    balance_eth = w3.from_wei(balance, 'ether')
    print(f"  [{i}] {acc}")
    print(f"      Balance: {balance_eth} ETH")

# Tạo account mới
print("\n" + "="*60)
print("Creating new account...")
print("="*60)

# Tạo account với eth_account
new_account = Account.create()
address = new_account.address
private_key = new_account.key.hex()

print(f"\nNew account created!")
print(f"Address: {address}")
print(f"Private Key: {private_key}")

# Lưu thông tin
account_info = {
    "address": address,
    "private_key": private_key,
    "password": "uit"
}

with open("account_info.json", "w") as f:
    json.dump(account_info, f, indent=2)

print(f"\nAccount info saved to: account_info.json")

# Chuyển 100 ETH từ account[0]
print("\n" + "="*60)
print("Transferring 100 ETH to new account...")
print("="*60)

from_account = accounts[0]
tx = {
    'from': from_account,
    'to': address,
    'value': w3.to_wei(100, 'ether'),
    'gas': 21000,
    'gasPrice': w3.eth.gas_price
}

try:
    tx_hash = w3.eth.send_transaction(tx)
    print(f"Transaction sent: {tx_hash.hex()}")
    
    # Đợi transaction
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    print(f"Transaction confirmed in block {receipt['blockNumber']}")
    
    # Kiểm tra balance mới
    new_balance = w3.eth.get_balance(address)
    new_balance_eth = w3.from_wei(new_balance, 'ether')
    print(f"New account balance: {new_balance_eth} ETH")
    
except Exception as e:
    print(f"Error: {e}")

print("\n" + "="*60)
print("SETUP COMPLETE!")