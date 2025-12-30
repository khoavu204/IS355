from web3 import Web3

# Kết nối với Ganache RPC
w3 = Web3(Web3.HTTPProvider('http://127.0.0.1:7545'))

# tài khoản thứ 3 
sender_private_key = "0xeca85313dfa088d190a0f1317aaacd90511c643daf4dd22fc956c747fc95a715"  
sender_address = "0x6A4c3861efd217e12B90Dd1d28de41BC1a400C07"  

# tài khoản thứ 6 
recipient_address = "0x90fc97E0E4b2CeD3a76017D601F33284E72BE52c"  

# chuyển 5 ETH
amount = Web3.to_wei(5, 'ether') 

# Xây dựng giao dịch
transaction = {
    'from': sender_address,
    'to': recipient_address,
    'value': amount,  
    'gas': 21000,  
    'gasPrice': w3.to_wei('50', 'gwei'),  
    'nonce': w3.eth.get_transaction_count(sender_address),  
}

# Ký giao dịch bằng private key
signed_transaction = w3.eth.account.sign_transaction(transaction, sender_private_key)

# Gửi giao dịch lên blockchain
transaction_hash = w3.eth.send_raw_transaction(signed_transaction.raw_transaction)

# In hash giao dịch
print(transaction_hash.hex())

