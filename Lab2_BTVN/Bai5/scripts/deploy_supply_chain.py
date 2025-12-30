from ape import accounts, project

def main():
    # Load account quản lý
    manager = accounts.load("supplychain")  
    
    print(f"Deploying from account: {manager.address}")
    print(f"Account balance: {manager.balance / 10**18} ETH")
    
    # Deploy contract
    supply_chain = manager.deploy(project.SupplyChain)
    print(f"\nContract deployed at: {supply_chain.address}")
    
    return supply_chain