from web3 import Web3

w3 = Web3(Web3.HTTPProvider('http://127.0.0.1:7545'))
print(f"Python script is connected? {w3.is_connected()}")

# Số dư tài khoản thứ 3
account_balance = w3.eth.get_balance('0x6A4c3861efd217e12B90Dd1d28de41BC1a400C07')
print(f"The balance of the 3rd account is {account_balance}")