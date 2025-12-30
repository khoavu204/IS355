from ape import accounts, networks

with networks.parse_network_choice("ethereum:local:http://127.0.0.1:8545"):
    acc = accounts.load("debtbook")
    balance_wei = acc.balance
    balance_eth = balance_wei / 10**18
    
    print(f"Address: {acc.address}")
    print(f"Balance: {balance_eth} ETH")