# @version ^0.4.3

balances: public(HashMap[address, uint256])

@deploy
def __init__():
	# Give the deployer 10,000 tokens
	self.balances[msg.sender] = 10000

@external
def transfer(_to: address, _amount: uint256) -> bool:
	# Ensure sender has enough balance
	assert self.balances[msg.sender] >= _amount
	self.balances[msg.sender] -= _amount
	self.balances[_to] += _amount
	return True

