"""
Script tuong tac voi CrowdSaleToken contract
"""
from web3 import Web3
import json

# Ket noi den Ganache
w3 = Web3(Web3.HTTPProvider('http://127.0.0.1:8545'))

if not w3.is_connected():
    print("Khong the ket noi den Ethereum node!")
    exit(1)

# Doc contract address
try:
    with open('build/contract_address.txt', 'r') as f:
        contract_address = f.read().strip()
    
    with open('build/abi.json', 'r') as f:
        abi = json.load(f)
except FileNotFoundError:
    print("Loi: Chua deploy contract. Hay chay deploy.py truoc!")
    exit(1)

# Tao contract instance
contract = w3.eth.contract(address=contract_address, abi=abi)

# Lay accounts
deployer = w3.eth.accounts[0]
buyer1 = w3.eth.accounts[1]
buyer2 = w3.eth.accounts[2]

print("="*60)
print("TEST CROWDSALE TOKEN CONTRACT")
print("="*60)
print(f"Contract address: {contract_address}")
print(f"Deployer (Beneficiary): {deployer}")
print(f"Buyer 1: {buyer1}")
print(f"Buyer 2: {buyer2}")

def show_status():
    """Hien thi trang thai hien tai cua contract"""
    print("\n" + "-"*60)
    print("TRANG THAI HIEN TAI:")
    print("-"*60)
    amount_raised = contract.functions.amountRaised().call()
    print(f"Amount Raised: {w3.from_wei(amount_raised, 'ether')} ETH")
    print(f"Funding Goal Reached: {contract.functions.fundingGoalReached().call()}")
    print(f"Crowdsale Closed: {contract.functions.crowdsaleClosed().call()}")
    
    # Hien thi balance cua cac account
    deployer_balance = contract.functions.balanceOf(deployer).call()
    buyer1_balance = contract.functions.balanceOf(buyer1).call()
    buyer2_balance = contract.functions.balanceOf(buyer2).call()
    
    decimals = contract.functions.decimals().call()
    print(f"\nToken Balances:")
    print(f"  Deployer: {deployer_balance / 10**decimals:,.2f} tokens")
    print(f"  Buyer 1: {buyer1_balance / 10**decimals:,.2f} tokens")
    print(f"  Buyer 2: {buyer2_balance / 10**decimals:,.2f} tokens")
    
    # Hien thi ETH balance
    print(f"\nETH Balances:")
    print(f"  Contract: {w3.from_wei(w3.eth.get_balance(contract_address), 'ether')} ETH")
    print(f"  Deployer: {w3.from_wei(w3.eth.get_balance(deployer), 'ether'):.2f} ETH")
    print(f"  Buyer 1: {w3.from_wei(w3.eth.get_balance(buyer1), 'ether'):.2f} ETH")
    print(f"  Buyer 2: {w3.from_wei(w3.eth.get_balance(buyer2), 'ether'):.2f} ETH")

def buy_tokens(buyer, eth_amount):
    """Mua token bang cach gui ETH"""
    print(f"\n{'='*60}")
    print(f"{buyer} mua token voi {eth_amount} ETH...")
    
    try:
        tx_hash = w3.eth.send_transaction({
            'from': buyer,
            'to': contract_address,
            'value': w3.to_wei(eth_amount, 'ether'),
            'gas': 200000
        })
        
        receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
        
        if receipt.status == 1:
            print(f"✓ Giao dich thanh cong!")
            print(f"  Transaction hash: {tx_hash.hex()}")
            print(f"  Gas used: {receipt.gasUsed:,}")
            
            # Tinh so token nhan duoc
            price = contract.functions.price().call()
            tokens = w3.to_wei(eth_amount, 'ether') // price
            decimals = contract.functions.decimals().call()
            print(f"  Tokens received: {tokens / 10**decimals:,.2f} tokens")
        else:
            print(f"✗ Giao dich that bai!")
            
    except Exception as e:
        print(f"✗ Loi: {str(e)}")

# Test 1: Buyer 1 mua token
print("\n" + "="*60)
print("TEST 1: Buyer 1 mua 5 ETH token")
print("="*60)
show_status()
buy_tokens(buyer1, 5)
show_status()

# Test 2: Buyer 2 mua token
print("\n" + "="*60)
print("TEST 2: Buyer 2 mua 10 ETH token")
print("="*60)
buy_tokens(buyer2, 10)
show_status()

# Test 3: Buyer 1 mua them token
print("\n" + "="*60)
print("TEST 3: Buyer 1 mua them 20 ETH token")
print("="*60)
buy_tokens(buyer1, 20)
show_status()

# Test 4: Transfer token
print("\n" + "="*60)
print("TEST 4: Buyer 1 chuyen 100 token cho Buyer 2")
print("="*60)

try:
    decimals = contract.functions.decimals().call()
    amount = int(100 * 10**decimals)
    
    tx_hash = contract.functions.transfer(buyer2, amount).transact({'from': buyer1})
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    
    if receipt.status == 1:
        print("✓ Transfer thanh cong!")
    else:
        print("✗ Transfer that bai!")
except Exception as e:
    print(f"✗ Loi: {str(e)}")

show_status()

print("\n" + "="*60)
print("Ket thuc test!")
print("="*60)
print("\nGhi chu:")
print("- De ket thuc crowdsale, goi: contract.functions.checkGoalReached().transact()")
print("- De rut tien, goi: contract.functions.safeWithdrawal().transact()")
