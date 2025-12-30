import pytest

@pytest.fixture
def deployer(accounts):
    return accounts[0]

@pytest.fixture
def contract(deployer, project):
    return deployer.deploy(project.SimpleStorage)

def test_retrieve(contract):
    num = contract.retrieve.call()
    assert num == 0  # kiểm tra giá trị mặc định ban đầu = 0

def test_store(contract, deployer):
    contract.store(19, sender=deployer)
    num = contract.retrieve.call()
    assert num == 19  # kiểm tra giá trị lưu đúng
