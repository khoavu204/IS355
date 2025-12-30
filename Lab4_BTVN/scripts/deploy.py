"""
Script deploy CrowdSaleToken smart contract
"""
from web3 import Web3
from eth_account import Account
import json
import os

# Ket noi den Ganache local
w3 = Web3(Web3.HTTPProvider('http://127.0.0.1:8545'))

# Kiem tra ket noi
if not w3.is_connected():
    print("Khong the ket noi den Ethereum node!")
    print("Hay chay Ganache truoc khi chay script nay")
    exit(1)

print("Da ket noi den Ethereum node thanh cong!")
print(f"Chain ID: {w3.eth.chain_id}")

# Lay account tu Ganache (account dau tien)
deployer = w3.eth.accounts[0]
print(f"\nDeployer address: {deployer}")
print(f"Balance: {w3.from_wei(w3.eth.get_balance(deployer), 'ether')} ETH")

# Doc ABI va bytecode
# Can chay: vyper -f abi contracts/CrowdSaleToken_22520693.vy > build/abi.json
# Can chay: vyper -f bytecode contracts/CrowdSaleToken_22520693.vy > build/bytecode.txt
try:
    with open('build/abi.json', 'r') as f:
        abi = json.load(f)
    
    with open('build/bytecode.txt', 'r') as f:
        bytecode = f.read().strip()
except FileNotFoundError as e:
    print(f"\nLoi: Khong tim thay file {e.filename}")
    print("\nHay chay cac lenh sau truoc:")
    print("  mkdir build")
    print("  vyper -f abi contracts/CrowdSaleToken_22520693.vy > build/abi.json")
    print("  vyper -f bytecode contracts/CrowdSaleToken_22520693.vy > build/bytecode.txt")
    exit(1)

# Thong tin token
TOKEN_NAME = "CrowdSale Token"
TOKEN_SYMBOL = "CST"
TOKEN_DECIMALS = 18
TOKEN_SUPPLY = 1000000  # 1 million tokens

print(f"\nThong tin token:")
print(f"  Name: {TOKEN_NAME}")
print(f"  Symbol: {TOKEN_SYMBOL}")
print(f"  Decimals: {TOKEN_DECIMALS}")
print(f"  Total Supply: {TOKEN_SUPPLY:,} tokens")

# Tao contract object
Contract = w3.eth.contract(abi=abi, bytecode=bytecode)

# Deploy contract
print("\nDang deploy contract...")
tx_hash = Contract.constructor(
    TOKEN_NAME,
    TOKEN_SYMBOL,
    TOKEN_DECIMALS,
    TOKEN_SUPPLY
).transact({'from': deployer})

# Cho transaction duoc confirm
tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

print(f"\nContract da duoc deploy thanh cong!")
print(f"Contract address: {tx_receipt.contractAddress}")
print(f"Gas used: {tx_receipt.gasUsed:,}")
print(f"Block number: {tx_receipt.blockNumber}")

# Luu contract address
with open('build/contract_address.txt', 'w') as f:
    f.write(tx_receipt.contractAddress)

# Tao instance de tuong tac
contract = w3.eth.contract(address=tx_receipt.contractAddress, abi=abi)

# Hien thi thong tin contract
print("\n" + "="*60)
print("THONG TIN CONTRACT")
print("="*60)

print(f"Name: {contract.functions.name().call()}")
print(f"Symbol: {contract.functions.symbol().call()}")
print(f"Decimals: {contract.functions.decimals().call()}")
print(f"Total Supply: {contract.functions.totalSupply().call() / 10**TOKEN_DECIMALS:,.0f} tokens")
print(f"Beneficiary: {contract.functions.beneficiary().call()}")
print(f"Min Funding Goal: {w3.from_wei(contract.functions.minFundingGoal().call(), 'ether')} ETH")
print(f"Max Funding Goal: {w3.from_wei(contract.functions.maxFundingGoal().call(), 'ether')} ETH")
print(f"Price per token: {w3.from_wei(contract.functions.price().call(), 'ether')} ETH")
print(f"Deadline: {contract.functions.deadline().call()} (Unix timestamp)")
print(f"Amount Raised: {w3.from_wei(contract.functions.amountRaised().call(), 'ether')} ETH")
print(f"Funding Goal Reached: {contract.functions.fundingGoalReached().call()}")
print(f"Crowdsale Closed: {contract.functions.crowdsaleClosed().call()}")

print("\n" + "="*60)
print("Deploy thanh cong! Co the su dung interact.py de test contract")
print("="*60)
