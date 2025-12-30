import pytest
from ape import accounts, project

@pytest.fixture
def voting_contract(accounts):
    """Deploy contract để test"""
    return accounts[0].deploy(project.Voting)

def test_add_candidate(voting_contract, accounts):
    """Test thêm ứng cử viên"""
    owner = accounts[0]
    
    # Thêm ứng cử viên
    voting_contract.addCandidate("Alice", sender=owner)
    
    # Kiểm tra
    assert voting_contract.candidateCount() == 1
    name, votes = voting_contract.getCandidate(1)
    assert name == "Alice"
    assert votes == 0

def test_only_owner_can_add_candidate(voting_contract, accounts):
    """Test chỉ owner mới được thêm ứng cử viên"""
    non_owner = accounts[1]
    
    with pytest.raises(Exception):
        voting_contract.addCandidate("Bob", sender=non_owner)

def test_voting(voting_contract, accounts):
    """Test bỏ phiếu"""
    owner = accounts[0]
    voter = accounts[1]
    
    # Thêm ứng cử viên
    voting_contract.addCandidate("Alice", sender=owner)
    
    # Bỏ phiếu
    voting_contract.vote(1, sender=voter)
    
    # Kiểm tra
    assert voting_contract.hasVoted(voter.address) == True
    name, votes = voting_contract.getCandidate(1)
    assert votes == 1

def test_cannot_vote_twice(voting_contract, accounts):
    """Test không thể bỏ phiếu 2 lần"""
    owner = accounts[0]
    voter = accounts[1]
    
    voting_contract.addCandidate("Alice", sender=owner)
    voting_contract.vote(1, sender=voter)
    
    # Thử bỏ phiếu lần 2
    with pytest.raises(Exception):
        voting_contract.vote(1, sender=voter)

def test_get_winner(voting_contract, accounts):
    """Test lấy người chiến thắng"""
    owner = accounts[0]
    
    # Thêm ứng cử viên
    voting_contract.addCandidate("Alice", sender=owner)
    voting_contract.addCandidate("Bob", sender=owner)
    voting_contract.addCandidate("Charlie", sender=owner)
    
    # Bỏ phiếu
    voting_contract.vote(1, sender=accounts[1])  # Alice
    voting_contract.vote(2, sender=accounts[2])  # Bob
    voting_contract.vote(1, sender=accounts[3])  # Alice
    
    # Kiểm tra người chiến thắng
    winner_id, winner_name, winner_votes = voting_contract.getWinner()
    assert winner_id == 1
    assert winner_name == "Alice"
    assert winner_votes == 2