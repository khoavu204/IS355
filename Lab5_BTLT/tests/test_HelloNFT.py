from ape.exceptions import ContractLogicError
import pytest

@pytest.fixture
def erc721_contract(deployer, project):
    return deployer.deploy(project.HelloNFT)

@pytest.fixture
def mint_nfts(erc721_contract, deployer):
    for i in range(5):
        erc721_contract.mint(deployer, i, sender=deployer)
    return erc721_contract

# Test functions
def test_init(erc721_contract, deployer):
    assert "Hello NFT" == erc721_contract.name()
    assert "HEL" == erc721_contract.symbol()

def test_balanceOf(erc721_contract, deployer, mint_nfts):
    assert 5 == erc721_contract.balanceOf(deployer)

def test_ownerOf(erc721_contract, deployer, mint_nfts):
    for i in range(5):
        assert deployer == erc721_contract.ownerOf(i)

def test_transfer(erc721_contract, deployer, mint_nfts, accounts):
    user = accounts[1]
    nftId = 2
    assert 5 == erc721_contract.balanceOf(deployer)
    assert 0 == erc721_contract.balanceOf(user)
    assert deployer == erc721_contract.ownerOf(nftId)
    erc721_contract.transferFrom(deployer, user, nftId, sender=deployer)
    assert 4 == erc721_contract.balanceOf(deployer)
    assert 1 == erc721_contract.balanceOf(user)
    assert user == erc721_contract.ownerOf(nftId)

def test_approve(erc721_contract, deployer, mint_nfts, accounts):
    """Test approve function - allows another address to transfer a specific NFT"""
    user = accounts[1]
    nftId = 0
    
    # Initially, user is not approved
    assert erc721_contract.getApproved(nftId) != user
    
    # Deployer approves user for nftId
    erc721_contract.approve(user, nftId, sender=deployer)
    
    # Now user should be approved
    assert erc721_contract.getApproved(nftId) == user
    
    # User can now transfer the NFT on behalf of deployer
    user2 = accounts[2]
    erc721_contract.transferFrom(deployer, user2, nftId, sender=user)
    
    # Verify the transfer happened
    assert erc721_contract.ownerOf(nftId) == user2

def test_setApprovalForAll(erc721_contract, deployer, mint_nfts, accounts):
    """Test setApprovalForAll - allows an operator to manage all NFTs of owner"""
    operator = accounts[1]
    user = accounts[2]
    
    # Initially, operator is not approved for all
    assert erc721_contract.isApprovedForAll(deployer, operator) == False
    
    # Deployer sets operator as approved for all NFTs
    erc721_contract.setApprovalForAll(operator, True, sender=deployer)
    
    # Now operator should be approved for all
    assert erc721_contract.isApprovedForAll(deployer, operator) == True
    
    # Operator can transfer any NFT owned by deployer
    nftId = 1
    erc721_contract.transferFrom(deployer, user, nftId, sender=operator)
    
    # Verify the transfer happened
    assert erc721_contract.ownerOf(nftId) == user
    
    # Deployer can revoke approval
    erc721_contract.setApprovalForAll(operator, False, sender=deployer)
    assert erc721_contract.isApprovedForAll(deployer, operator) == False
