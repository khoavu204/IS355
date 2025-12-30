# @version ^0.3.0

# Cấu trúc lưu thông tin ứng cử viên
struct Candidate:
    name: String[100]
    voteCount: uint256

# Biến lưu trữ
owner: public(address)
candidates: public(HashMap[uint256, Candidate])
candidateCount: public(uint256)
voters: public(HashMap[address, bool])

# Giới hạn số lượng ứng cử viên tối đa
MAX_CANDIDATES: constant(uint256) = 100

# Event để log các hoạt động
event CandidateAdded:
    candidateId: indexed(uint256)
    name: String[100]

event Voted:
    voter: indexed(address)
    candidateId: indexed(uint256)

@external
def __init__():
    """Khởi tạo contract, set owner"""
    self.owner = msg.sender
    self.candidateCount = 0

@external
def addCandidate(_name: String[100]):
    """Thêm ứng cử viên - chỉ owner được phép"""
    assert msg.sender == self.owner, "Only owner can add candidates"
    assert self.candidateCount < MAX_CANDIDATES, "Maximum candidates reached"
    
    self.candidateCount += 1
    self.candidates[self.candidateCount] = Candidate({
        name: _name,
        voteCount: 0
    })
    
    log CandidateAdded(self.candidateCount, _name)

@external
def vote(_candidateId: uint256):
    """Bỏ phiếu cho ứng cử viên"""
    # Kiểm tra chưa bỏ phiếu trước đó
    assert not self.voters[msg.sender], "You have already voted"
    
    # Kiểm tra ứng cử viên hợp lệ
    assert _candidateId > 0 and _candidateId <= self.candidateCount, "Invalid candidate"
    
    # Đánh dấu đã bỏ phiếu
    self.voters[msg.sender] = True
    
    # Tăng số phiếu cho ứng cử viên
    self.candidates[_candidateId].voteCount += 1
    
    log Voted(msg.sender, _candidateId)

@external
@view
def getCandidate(_candidateId: uint256) -> (String[100], uint256):
    """Lấy thông tin ứng cử viên"""
    assert _candidateId > 0 and _candidateId <= self.candidateCount, "Invalid candidate"
    candidate: Candidate = self.candidates[_candidateId]
    return (candidate.name, candidate.voteCount)

@external
@view
def getWinner() -> (uint256, String[100], uint256):
    """Trả về ứng viên có nhiều phiếu nhất"""
    assert self.candidateCount > 0, "No candidates available"
    
    winningVoteCount: uint256 = 0
    winnerId: uint256 = 1
    
    # Sử dụng vòng lặp với MAX_CANDIDATES và break khi đủ
    for i in range(1, MAX_CANDIDATES + 1):
        if i > self.candidateCount:
            break
        if self.candidates[i].voteCount > winningVoteCount:
            winningVoteCount = self.candidates[i].voteCount
            winnerId = i
    
    winner: Candidate = self.candidates[winnerId]
    return (winnerId, winner.name, winner.voteCount)

@external
@view
def hasVoted(_voter: address) -> bool:
    """Kiểm tra địa chỉ đã bỏ phiếu chưa"""
    return self.voters[_voter]