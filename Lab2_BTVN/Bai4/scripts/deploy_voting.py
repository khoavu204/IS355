from ape import accounts, project

def main():
    # Kết nối với account đã tạo alias 
    deployer = accounts.load("bai4")
    
    print(f"Deploying from account: {deployer.address}")
    print(f"Account balance: {deployer.balance / 10**18} ETH")
    
    # Deploy contract
    voting_contract = deployer.deploy(project.Voting)
    print(f"Contract deployed at: {voting_contract.address}")
    
    # Thêm 3 ứng cử viên
    candidates = ["Alice", "Bob", "Charlie"]
    
    for candidate in candidates:
        tx = voting_contract.addCandidate(candidate, sender=deployer)
        print(f"Added candidate: {candidate}")
        print(f"Transaction hash: {tx.txn_hash}")
    
    # Hiển thị danh sách ứng cử viên
    print("\n=== Danh sách ứng cử viên ===")
    candidate_count = voting_contract.candidateCount()
    for i in range(1, candidate_count + 1):
        name, votes = voting_contract.getCandidate(i)
        print(f"ID {i}: {name} - Votes: {votes}")
    
    return voting_contract