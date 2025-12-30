# pragma version ^0.4.0

# ============================================
# DIGITAL CHARACTER COLLECTION (DCC) NFT
# ERC-721 Standard for Game Character System
# ============================================

# === EVENTS ===
# ERC-721 Standard Event: Emitted when NFT is transferred (including mint and burn)
event Transfer:
    sender: indexed(address)
    receiver: indexed(address)
    tokenId: indexed(uint256)

# ERC-721 Standard Event: Emitted when approval is granted
event Approval:
    owner: indexed(address)
    approved: indexed(address)
    tokenId: indexed(uint256)

# ERC-721 Standard Event: Emitted when operator approval is set/revoked
event ApprovalForAll:
    owner: indexed(address)
    operator: indexed(address)
    approved: bool

# Custom Event: Emitted when new NFT is minted
event Minted:
    to: indexed(address)
    tokenId: indexed(uint256)
    name: String[100]
    description: String[500]

# === STATE VARIABLES ===
# Basic collection info
name: public(String[50])
symbol: public(String[10])
minter: public(address)
baseURI: public(String[200])

# NFT storage mappings
owners: HashMap[uint256, address]
balances: HashMap[address, uint256]
approvals: HashMap[uint256, address]
operatorApprovals: HashMap[address, HashMap[address, bool]]

# Character metadata storage
characterNames: HashMap[uint256, String[100]]
characterDescriptions: HashMap[uint256, String[500]]

# Total supply counter
totalSupply: public(uint256)

# === CONSTRUCTOR ===
@deploy
def __init__(_name: String[50], _symbol: String[10], _baseURI: String[200]):
    self.name = _name
    self.symbol = _symbol
    self.baseURI = _baseURI
    self.minter = msg.sender
    self.totalSupply = 0

# === ERC-721 STANDARD FUNCTIONS ===

@view
@external
def balanceOf(_owner: address) -> uint256:
    assert _owner != empty(address), "ERC721: balance query for zero address"
    return self.balances[_owner]

@view
@external
def ownerOf(_tokenId: uint256) -> address:
    owner: address = self.owners[_tokenId]
    assert owner != empty(address), "ERC721: owner query for nonexistent token"
    return owner

@view
@external
def getApproved(_tokenId: uint256) -> address:
    assert self.owners[_tokenId] != empty(address), "ERC721: approved query for nonexistent token"
    return self.approvals[_tokenId]

@view
@external
def isApprovedForAll(_owner: address, _operator: address) -> bool:
    return self.operatorApprovals[_owner][_operator]

@external
def approve(_approved: address, _tokenId: uint256):
    owner: address = self.owners[_tokenId]
    assert owner != empty(address), "ERC721: approval for nonexistent token"
    assert msg.sender == owner or self.operatorApprovals[owner][msg.sender], "ERC721: approve caller is not owner nor approved for all"
    
    self.approvals[_tokenId] = _approved
    log Approval(owner, _approved, _tokenId)

@external
def setApprovalForAll(_operator: address, _approved: bool):
    assert _operator != msg.sender, "ERC721: approve to caller"
    self.operatorApprovals[msg.sender][_operator] = _approved
    log ApprovalForAll(msg.sender, _operator, _approved)

@external
def transferFrom(_from: address, _to: address, _tokenId: uint256):
    assert self._isApprovedOrOwner(msg.sender, _tokenId), "ERC721: transfer caller is not owner nor approved"
    self._transfer(_from, _to, _tokenId)

@external
def safeTransferFrom(_from: address, _to: address, _tokenId: uint256, _data: Bytes[1024] = b""):
    assert self._isApprovedOrOwner(msg.sender, _tokenId), "ERC721: transfer caller is not owner nor approved"
    self._transfer(_from, _to, _tokenId)

# === CUSTOM FUNCTIONS ===

@external
def mint(_to: address, _tokenId: uint256, _name: String[100], _description: String[500]):
    # Only minter can mint
    assert msg.sender == self.minter, "DCC: caller is not the minter"
    # Valid recipient address
    assert _to != empty(address), "DCC: mint to zero address"
    # Token must not exist
    assert self.owners[_tokenId] == empty(address), "DCC: token already minted"
    
    # Create owner for token
    self.owners[_tokenId] = _to
    self.balances[_to] += 1
    self.totalSupply += 1
    
    # Store name and description in HashMap
    self.characterNames[_tokenId] = _name
    self.characterDescriptions[_tokenId] = _description
    
    # Emit Transfer event (from 0x0 = mint)
    log Transfer(empty(address), _to, _tokenId)
    # Emit Minted event
    log Minted(_to, _tokenId, _name, _description)

@external
def burn(_tokenId: uint256):
    owner: address = self.owners[_tokenId]
    assert owner != empty(address), "DCC: burn of nonexistent token"
    assert self._isApprovedOrOwner(msg.sender, _tokenId), "DCC: caller is not owner nor approved"
    
    # Clear approval
    self.approvals[_tokenId] = empty(address)
    
    # Update balance
    self.balances[owner] -= 1
    self.totalSupply -= 1
    
    # Transfer to zero address (destroy ownership)
    self.owners[_tokenId] = empty(address)
    
    # Clear name & description
    self.characterNames[_tokenId] = ""
    self.characterDescriptions[_tokenId] = ""
    
    # Emit Transfer to 0x0 (ERC-721 standard for burn)
    log Transfer(owner, empty(address), _tokenId)

@view
@external
def tokenURI(_tokenId: uint256) -> String[1000]:
    assert self.owners[_tokenId] != empty(address), "DCC: URI query for nonexistent token"
    
    # Build JSON metadata
    return concat(
        '{"name": "',
        self.characterNames[_tokenId],
        '", "description": "',
        self.characterDescriptions[_tokenId],
        '", "image": "',
        self.baseURI,
        '"}'
    )

@view
@external
def getCharacterName(_tokenId: uint256) -> String[100]:
    assert self.owners[_tokenId] != empty(address), "DCC: query for nonexistent token"
    return self.characterNames[_tokenId]

@view
@external
def getCharacterDescription(_tokenId: uint256) -> String[500]:
    assert self.owners[_tokenId] != empty(address), "DCC: query for nonexistent token"
    return self.characterDescriptions[_tokenId]

@view
@external
def exists(_tokenId: uint256) -> bool:
    return self.owners[_tokenId] != empty(address)

# === INTERNAL FUNCTIONS ===

@internal
def _transfer(_from: address, _to: address, _tokenId: uint256):
    assert self.owners[_tokenId] == _from, "ERC721: transfer from incorrect owner"
    assert _to != empty(address), "ERC721: transfer to zero address"
    
    # Clear old approval
    self.approvals[_tokenId] = empty(address)
    
    # Update balances
    self.balances[_from] -= 1
    self.balances[_to] += 1
    
    # Update owner
    self.owners[_tokenId] = _to
    
    log Transfer(_from, _to, _tokenId)

@view
@internal
def _isApprovedOrOwner(_spender: address, _tokenId: uint256) -> bool:
    owner: address = self.owners[_tokenId]
    return (_spender == owner or 
            self.approvals[_tokenId] == _spender or 
            self.operatorApprovals[owner][_spender])

# === ERC-165 SUPPORT ===
@view
@external
def supportsInterface(_interfaceId: bytes4) -> bool:
    return _interfaceId in [
        0x01ffc9a7,  # ERC-165
        0x80ac58cd,  # ERC-721
    ]
