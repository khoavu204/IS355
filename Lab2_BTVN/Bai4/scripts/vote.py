from ape import accounts, project, Contract
import sys

def main():
    # Địa chỉ contract đã deploy (thay bằng địa chỉ thực tế)
    contract_address = input("Nhập địa chỉ contract: ")
    
    # Load contract
    voting_contract = Contract(contract_address)
    
    # Load 3 tài khoản từ Geth
    # [Inference] Giả sử bạn đã tạo sẵn 3 account alias: voter1, voter2, voter3
    voters = []
    for i in range(1, 4):
        account_name = f"voter{i}"
        try:
            voter = accounts.load(account_name)
            voters.append(voter)
            print(f"Loaded {account_name}: {voter.address}")
        except Exception as e:
            print(f"Error loading {account_name}: {e}")
            print(f"Vui lòng tạo account alias '{account_name}' trước")
            sys.exit(1)
    
    # Hiển thị danh sách ứng cử viên
    print("\n=== Danh sách ứng cử viên ===")
    candidate_count = voting_contract.candidateCount()
    for i in range(1, candidate_count + 1):
        name, votes = voting_contract.getCandidate(i)
        print(f"ID {i}: {name} - Votes: {votes}")
    
    # Mỗi voter bỏ phiếu
    votes_map = {
        0: 1,  # voter1 vote cho candidate 1 (Alice)
        1: 2,  # voter2 vote cho candidate 2 (Bob)
        2: 1   # voter3 vote cho candidate 1 (Alice)
    }
    
    print("\n=== Bắt đầu bỏ phiếu ===")
    for idx, voter in enumerate(voters):
        candidate_id = votes_map[idx]
        
        # Kiểm tra đã bỏ phiếu chưa
        if voting_contract.hasVoted(voter.address):
            print(f"{voter.address} đã bỏ phiếu rồi!")
            continue
        
        try:
            tx = voting_contract.vote(candidate_id, sender=voter)
            candidate_name, _ = voting_contract.getCandidate(candidate_id)
            print(f"✓ {voter.address} voted for {candidate_name}")
            print(f"  Transaction: {tx.txn_hash}")
        except Exception as e:
            print(f"✗ Error voting: {e}")
    
    # Hiển thị kết quả
    print("\n=== Kết quả sau khi bỏ phiếu ===")
    for i in range(1, candidate_count + 1):
        name, votes = voting_contract.getCandidate(i)
        print(f"ID {i}: {name} - Votes: {votes}")
    
    # Công bố người chiến thắng
    print("\n=== NGƯỜI CHIẾN THẮNG ===")
    winner_id, winner_name, winner_votes = voting_contract.getWinner()
    print(f" Candidate ID {winner_id}: {winner_name}")
    print(f" Total votes: {winner_votes}")