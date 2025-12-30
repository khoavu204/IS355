# @version ^0.4.3

owner: public(address)
balances: public(HashMap[address, uint256])
totalSupply: public(uint256)
lastWithdrawDate: public(uint256)
totalWithdrawn: public(uint256)  # DÒNG 1: Thêm biến mới

@payable
@deploy
def __init__():
    self.owner = msg.sender
    self.balances[self.owner] = msg.value
    self.totalSupply = self.balances[self.owner]
    self.totalWithdrawn = 0  # DÒNG 2: Khởi tạo = 0

@external
def withdraw(amount: uint256):
    assert msg.sender == self.owner, "Only owner may withdraw"
    assert amount > 0 and amount <= self.balance, "Invalid amount"
    assert block.timestamp >= self.lastWithdrawDate + 30 * 86400, "Only once per month"
    self.lastWithdrawDate = block.timestamp
    
    # DÒNG 3: Sửa công thức maxAmount
    maxAmount: uint256 = self.totalWithdrawn + as_wei_value(1, "ether")
    
    assert amount <= maxAmount, "Exceeds allowed amount"
    send(self.owner, amount)
    
    self.totalWithdrawn += amount  # DÒNG 4: Cập nhật tổng đã rút

@payable
@external
def __default__():
    self.balances[msg.sender] += msg.value
    self.totalSupply += msg.value