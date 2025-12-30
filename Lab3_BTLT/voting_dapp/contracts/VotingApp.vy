struct Voter:
    weight: uint256
    voted: bool
    delegate: address
    vote: uint256

struct Proposal:
    name: String[100]
    voteCount: uint256


voters: public(HashMap[address, Voter])
proposals: public(HashMap[uint256, Proposal])
voterCount: public(uint256)
chairperson: public(address)
amountProposals: public(uint256)

MAX_NUM_PROPOSALS: constant(uint256) = 3


@deploy
def __init__():
    self.chairperson = msg.sender



@external
def addProposal(_proposaName: String[100]):
    assert msg.sender == self.chairperson
    i: uint256 = self.amountProposals
    # ✅ Sửa cách khởi tạo struct (không dùng {})
    self.proposals[i] = Proposal(name=_proposaName, voteCount=0)
    self.amountProposals += 1


@external
def giveRightToVote(voter: address, _weight: uint256):
    assert msg.sender == self.chairperson
    assert not self.voters[voter].voted
    assert self.voters[voter].weight == 0
    self.voters[voter].weight = _weight
    self.voterCount += 1


@external
def delegate(to: address):
    assert not self.voters[msg.sender].voted
    assert to != msg.sender
    assert to != empty(address)

    self.voters[msg.sender].voted = True
    self.voters[msg.sender].delegate = to

    self._forwardWeight(msg.sender)


@internal
def _forwardWeight(from_addr: address):
    delegatee: address = self.voters[from_addr].delegate
    if not self.voters[delegatee].voted:
        self.voters[delegatee].weight += self.voters[from_addr].weight
    else:
        proposal: uint256 = self.voters[delegatee].vote
        self.proposals[proposal].voteCount += self.voters[from_addr].weight
    self.voters[from_addr].weight = 0


@external
def vote(proposal: uint256):
    assert not self.voters[msg.sender].voted
    assert proposal < self.amountProposals

    self.voters[msg.sender].vote = proposal
    self.voters[msg.sender].voted = True
    self.proposals[proposal].voteCount += self.voters[msg.sender].weight
    self.voters[msg.sender].weight = 0


@internal
@view
def _winning_vote_count() -> uint256:
    winning_vote_count: uint256 = 0
    winning_proposal: uint256 = 0
    # ✅ Thêm kiểu dữ liệu cho biến vòng lặp (bắt buộc trong 0.3.10+)
    for i: uint256 in range(MAX_NUM_PROPOSALS):
        if self.proposals[i].voteCount > winning_vote_count:
            winning_vote_count = self.proposals[i].voteCount
            winning_proposal = i
    return winning_proposal


@external
@view
def winningProposal() -> uint256:
    return self._winning_vote_count()


@external
@view
def winnerName() -> String[100]:
    return self.proposals[self._winning_vote_count()].name
