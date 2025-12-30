from web3 import Web3
from eth_account import Account


# 1️. Kết nối tới node Geth đang chạy
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:8545"))
assert w3.is_connected(), "Không kết nối được tới Geth"


# 2️. Tài khoản dev mặc định (Geth tạo sẵn khi dùng --dev)
DEV_PRIVATE_KEY = "0xb71c71a67e1177ad4e901695e1b4b9ee17ae16c6668d313eac2f96dbcda3f291"
sender = Account.from_key(DEV_PRIVATE_KEY)
receiver = "0x1111111111111111111111111111111111111111"

print("Sender address:", sender.address)
print("Balance (ETH):", w3.from_wei(w3.eth.get_balance(sender.address), "ether"))

# 3️. Giao dịch 1: gas quá thấp (dự kiến thất bại)
tx_fail = {
    "chainId": 1337,
    "from": sender.address,
    "to": receiver,
    "value": w3.to_wei(1, "ether"),
    "gas": 1000,  # quá thấp
    "gasPrice": w3.to_wei(1, "gwei"),
    "nonce": w3.eth.get_transaction_count(sender.address),
}

signed_fail = w3.eth.account.sign_transaction(tx_fail, DEV_PRIVATE_KEY)

print("\n1. Gửi giao dịch gas thấp")
try:
    tx_hash_fail = w3.eth.send_raw_transaction(signed_fail.raw_transaction)
    receipt_fail = w3.eth.wait_for_transaction_receipt(tx_hash_fail)
    print("Giao dịch thành công!", receipt_fail)
except Exception as e:
    print("Giao dịch thất bại")
    print(e)

# 4️. Giao dịch 2: gas hợp lệ 
tx_ok = {
    "chainId": 1337,
    "from": sender.address,
    "to": receiver,
    "value": w3.to_wei(1, "ether"),
    "gas": 21000,  # đủ gas
    "gasPrice": w3.to_wei(1, "gwei"),
    "nonce": w3.eth.get_transaction_count(sender.address),
}

signed_ok = w3.eth.account.sign_transaction(tx_ok, DEV_PRIVATE_KEY)

print("\n2. Gửi giao dịch hợp lệ")
try:
    tx_hash_ok = w3.eth.send_raw_transaction(signed_ok.raw_transaction)
    receipt_ok = w3.eth.wait_for_transaction_receipt(tx_hash_ok)
    print("Giao dịch thành công!")
    print("Tx Hash:", tx_hash_ok.hex())
    print("Block:", receipt_ok["blockNumber"])
except Exception as e:
    print
