# @version ^0.4.0

owner: public(address)
debts: public(HashMap[address, uint256])

event DebtAdded:
    debtor: indexed(address)
    amount: uint256
    addedBy: address

@deploy
def __init__():
    self.owner = msg.sender

@external
def addDebt(debtor: address, amount_eth: uint256):
    assert msg.sender == self.owner, "Only owner can add debt"
    assert debtor != empty(address), "Invalid debtor address"

    amount_wei: uint256 = amount_eth * 10**18
    self.debts[debtor] += amount_wei

    # dùng kwargs thay vì positional args
    log DebtAdded(debtor=debtor, amount=amount_wei, addedBy=msg.sender)

@view
@external
def getDebt(debtor: address) -> uint256:
    return self.debts[debtor]

@view
@external
def getDebtInEth(debtor: address) -> uint256:
    # dùng chia lấy phần nguyên //
    return self.debts[debtor] // 10**18

@view
@external
def getOwner() -> address:
    return self.owner
