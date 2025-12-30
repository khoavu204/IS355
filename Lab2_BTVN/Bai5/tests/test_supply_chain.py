import pytest
from ape import accounts, project

@pytest.fixture
def supply_chain(accounts):
    """Deploy contract để test"""
    return accounts[0].deploy(project.SupplyChain)

def test_add_product(supply_chain, accounts):
    """Test thêm sản phẩm"""
    manager = accounts[0]
    
    # Thêm sản phẩm
    tx = supply_chain.addProduct(1, "Rau cải", sender=manager)
    
    # Kiểm tra
    assert supply_chain.productCount() == 1
    id, name, owner, status = supply_chain.getProduct(1)
    assert name == "Rau cải"
    assert owner == manager.address
    assert status == "Created"

def test_only_manager_can_add(supply_chain, accounts):
    """Test chỉ manager mới được thêm sản phẩm"""
    non_manager = accounts[1]
    
    with pytest.raises(Exception, match="Only manager can add products"):
        supply_chain.addProduct(1, "Test", sender=non_manager)

def test_transfer_product(supply_chain, accounts):
    """Test chuyển sản phẩm"""
    manager = accounts[0]
    farmer = accounts[1]
    
    # Thêm sản phẩm
    supply_chain.addProduct(1, "Rau cải", sender=manager)
    
    # Chuyển cho nông dân
    supply_chain.transferProduct(1, farmer.address, "At Farmer", sender=manager)
    
    # Kiểm tra
    id, name, owner, status = supply_chain.getProduct(1)
    assert owner == farmer.address
    assert status == "At Farmer"

def test_full_supply_chain(supply_chain, accounts):
    """Test toàn bộ chuỗi cung ứng"""
    manager = accounts[0]
    farmer = accounts[1]
    warehouse = accounts[2]
    market = accounts[3]
    
    # Thêm sản phẩm
    supply_chain.addProduct(1, "Rau cải sạch", sender=manager)
    
    # Chuyển qua từng bước
    supply_chain.transferProduct(1, farmer.address, "At Farmer", sender=manager)
    supply_chain.transferProduct(1, warehouse.address, "In Storage", sender=manager)
    supply_chain.transferProduct(1, market.address, "At Market", sender=manager)
    
    # Kiểm tra kết quả cuối
    id, name, owner, status = supply_chain.getProduct(1)
    assert owner == market.address
    assert status == "At Market"

def test_cannot_add_duplicate_id(supply_chain, accounts):
    """Test không thể thêm sản phẩm trùng ID"""
    manager = accounts[0]
    
    supply_chain.addProduct(1, "Product 1", sender=manager)
    
    with pytest.raises(Exception, match="Product ID already exists"):
        supply_chain.addProduct(1, "Product 2", sender=manager)

def test_get_nonexistent_product(supply_chain, accounts):
    """Test lấy sản phẩm không tồn tại"""
    with pytest.raises(Exception, match="Product does not exist"):
        supply_chain.getProduct(999)