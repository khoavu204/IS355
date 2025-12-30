from web3 import Web3

# Kết nối qua HTTP 
w3 = Web3(Web3.HTTPProvider('http://127.0.0.1:8545'))

# Kiểm tra kết nối
if not w3.is_connected():
    print("Không kết nối được với Geth. Hãy kiểm tra Geth đang chạy với --http enabled.")
    exit()

# 1. Số block hiện tại
block_number = w3.eth.block_number
print(f"1. Số block hiện tại: {block_number}")

# 2. Thông tin block mới nhất
latest_block = w3.eth.get_block('latest')
block_hash = latest_block['hash'].hex()
miner = latest_block['miner']
num_transactions = len(latest_block['transactions'])
print(f"2. Thông tin block mới nhất:")
print(f"- Hash: {block_hash}")
print(f"- Miner: {miner}")
print(f"- Số giao dịch: {num_transactions}")

# 3. Gas trung bình của block
if num_transactions == 0:
    avg_gas_price_wei = 0
    avg_gas_price_eth = 0
else:
    gas_prices = [w3.eth.get_transaction(tx_hash)['gasPrice'] for tx_hash in latest_block['transactions']]
    avg_gas_price_wei = sum(gas_prices) / len(gas_prices)
    avg_gas_price_eth = w3.from_wei(avg_gas_price_wei, 'ether')  # Chuyển sang ETH

print(f"3. Gas trung bình của block: {avg_gas_price_eth} ETH")