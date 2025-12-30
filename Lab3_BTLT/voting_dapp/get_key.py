from web3 import Web3

w3 = Web3(Web3.HTTPProvider('http://127.0.0.1:8545'))

if not w3.is_connected():
    raise Exception("Không thể kết nối đến Geth node")

# Đường dẫn tới file keystore của bạn
keystore_path = "my_keystore/UTC--2025-10-22T07-32-16.247036700Z--b0f3e26584c3313c082ce0e0493ac02054dcc726"

with open(keystore_path, 'r', encoding='utf-8') as keyfile:
    encrypted_key = keyfile.read()

password = "uit"

# Giải mã (decrypt) để lấy private key ở dạng bytes
private_key_bytes = w3.eth.account.decrypt(encrypted_key, password)

# Chuyển sang hex string (thêm 0x)
private_key_hex = "0x" + private_key_bytes.hex()

print("PRIVATE KEY (hex):", private_key_hex)
