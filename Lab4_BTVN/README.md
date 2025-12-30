# Huong dan su dung scripts

## Yeu cau

1. **Cai dat Python packages:**
```bash
pip install web3 eth-account
```

2. **Cai dat va chay Ganache:**
   - Download Ganache: https://trufflesuite.com/ganache/
   - Hoac dung Ganache CLI: `npm install -g ganache`
   - Chay: `ganache` (port mac dinh 8545)

3. **Compile contract:**
```bash
# Tao thu muc build
mkdir build

# Compile va tao ABI
vyper -f abi contracts/CrowdSaleToken_22520693.vy > build/abi.json

# Compile va tao bytecode
vyper -f bytecode contracts/CrowdSaleToken_22520693.vy > build/bytecode.txt
```

## Cach chay

### 1. Deploy contract
```bash
python scripts/deploy.py
```

Ket qua:
- Deploy contract len Ganache
- Hien thi thong tin contract
- Luu contract address vao `build/contract_address.txt`

### 2. Test contract
```bash
python scripts/interact.py
```

Cac test case:
- Buyer 1 mua 5 ETH token
- Buyer 2 mua 10 ETH token
- Buyer 1 mua them 20 ETH token
- Buyer 1 transfer 100 token cho Buyer 2
- Hien thi balance sau moi giao dich

## Cau truc thu muc

```
Lab4_BTVN/
├── contracts/
│   └── CrowdSaleToken_22520693.vy
├── scripts/
│   ├── deploy.py
│   └── interact.py
├── build/              # Duoc tao tu compile
│   ├── abi.json
│   ├── bytecode.txt
│   └── contract_address.txt
└── README.md
```

## Cac ham chinh trong contract

### Public/External Functions:
- `name()` - Tra ve ten token
- `symbol()` - Tra ve ky hieu token
- `decimals()` - Tra ve so chu so thap phan
- `totalSupply()` - Tra ve tong cung token
- `balanceOf(address)` - Tra ve so du token cua address
- `transfer(to, amount)` - Chuyen token
- `approve(spender, amount)` - Cho phep spender tieu token
- `transferFrom(from, to, amount)` - Chuyen token thay mat nguoi khac
- `checkGoalReached()` - Kiem tra dat muc tieu (sau deadline)
- `safeWithdrawal()` - Rut tien (beneficiary hoac investor)

### Crowdsale State Variables:
- `beneficiary` - Nguoi nhan ETH (chu so huu)
- `minFundingGoal` - Muc tieu toi thieu: 30 ETH
- `maxFundingGoal` - Muc tieu toi da: 50 ETH
- `amountRaised` - So ETH da thu duoc
- `deadline` - Thoi han (100 ngay)
- `price` - Gia token (0.01 ETH/token)
- `fundingGoalReached` - Da dat muc tieu chua
- `crowdsaleClosed` - Da dong crowdsale chua

## Vi du tuong tac thu cong

```python
from web3 import Web3
import json

w3 = Web3(Web3.HTTPProvider('http://127.0.0.1:8545'))

# Doc contract
with open('build/contract_address.txt') as f:
    address = f.read().strip()
with open('build/abi.json') as f:
    abi = json.load(f)

contract = w3.eth.contract(address=address, abi=abi)

# Xem thong tin
print(contract.functions.name().call())
print(contract.functions.symbol().call())

# Mua token (gui ETH)
buyer = w3.eth.accounts[1]
w3.eth.send_transaction({
    'from': buyer,
    'to': address,
    'value': w3.to_wei(5, 'ether')
})

# Kiem tra balance
balance = contract.functions.balanceOf(buyer).call()
print(f"Balance: {balance / 10**18} tokens")

# Ket thuc crowdsale (sau deadline)
contract.functions.checkGoalReached().transact({'from': w3.eth.accounts[0]})

# Rut tien
contract.functions.safeWithdrawal().transact({'from': w3.eth.accounts[0]})
```

## Luu y

1. **Ganache phai chay truoc** khi chay script
2. **Deadline**: Contract co deadline 100 ngay. De test checkGoalReached(), co the:
   - Doi 100 ngay (khong thuc te)
   - Sua code giam deadline xuong vd 60 giay
   - Dung Ganache time manipulation
3. **Price**: 1 token = 0.01 ETH (tuc 1 ETH = 100 tokens)
4. **Min/Max**: Phai dat 30-50 ETH moi thanh cong
