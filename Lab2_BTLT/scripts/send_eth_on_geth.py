from web3 import Web3

w3 = Web3(Web3.HTTPProvider('http://127.0.0.1:8545'))

if not w3.is_connected():
    raise Exception("Không thể kết nối đến Geth node")

with open("my_keystore/UTC--2025-10-07T07-52-07.714884200Z--cda8ca53cf505f23458e39120d3aa35eb53f4aad") as keyfile:
    encrypted_key = keyfile.read()
    password = "uit"

    sender_private_key = w3.eth.account.decrypt(encrypted_key, password)
    sender_address = w3.to_checksum_address("0xcda8ca53cf505F23458e39120D3aA35EB53f4Aad")
    recipient_address = w3.to_checksum_address("0x71562b71999873db5b286df957af199ec94617f7")

    # Kiểm tra số dư
    sender_balance = w3.eth.get_balance(sender_address)
    print(f"Số dư hiện tại: {w3.from_wei(sender_balance, 'ether')} ETH")

    amount = Web3.to_wei(2, 'ether')
    
    # Tính toán chi phí ước tính
    gas_price = Web3.to_wei('50', 'gwei')
    estimated_cost = amount + (21000 * gas_price)
    
    print(f"Chi phí ước tính: {w3.from_wei(estimated_cost, 'ether')} ETH")
    
    if sender_balance < estimated_cost:
        raise Exception(f"Không đủ số dư! Cần thêm {w3.from_wei(estimated_cost - sender_balance, 'ether')} ETH")

    transaction = {
        'chainId': 1337,
        'from': sender_address,
        'to': recipient_address,
        'value': amount,
        'gas': 21000,
        'gasPrice': gas_price,
        'nonce': w3.eth.get_transaction_count(sender_address),
    }

    signed_transaction = w3.eth.account.sign_transaction(transaction, sender_private_key)
    transaction_hash = w3.eth.send_raw_transaction(signed_transaction.raw_transaction)
    private_key_bytes = w3.eth.account.decrypt(encrypted_key, password)

    private_key_hex = private_key_bytes.hex()
    print("PRIVATE KEY (hex): 0x" + private_key_hex)
    print("Transaction hash:", w3.to_hex(transaction_hash))

    receipt = w3.eth.wait_for_transaction_receipt(transaction_hash)
    gas_used = receipt['gasUsed']
    fee_wei = gas_used * gas_price
    fee_eth = w3.from_wei(fee_wei, 'ether')

    print(f"Phí giao dịch: {fee_eth} ETH")
    print(f"Số tiền đã gửi: {w3.from_wei(amount, 'ether')} ETH")


