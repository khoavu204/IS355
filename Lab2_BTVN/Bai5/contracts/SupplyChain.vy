# @version ^0.3.0

# Cấu trúc sản phẩm
struct Product:
    id: uint256
    name: String[100]
    currentOwner: address
    status: String[50]
    exists: bool

# Biến lưu trữ
owner: public(address)
products: public(HashMap[uint256, Product])
productCount: public(uint256)

# Event để log mọi thay đổi
event ProductAdded:
    productId: indexed(uint256)
    name: String[100]
    owner: indexed(address)

event ProductUpdated:
    productId: indexed(uint256)
    newOwner: indexed(address)
    newStatus: String[50]
    timestamp: uint256

@external
def __init__():
    """Khởi tạo contract"""
    self.owner = msg.sender
    self.productCount = 0

@external
def addProduct(_id: uint256, _name: String[100]):
    """Thêm sản phẩm mới - chỉ owner (quản lý)"""
    assert msg.sender == self.owner, "Only manager can add products"
    assert not self.products[_id].exists, "Product ID already exists"
    
    self.products[_id] = Product({
        id: _id,
        name: _name,
        currentOwner: msg.sender,
        status: "Created",
        exists: True
    })
    
    self.productCount += 1
    
    log ProductAdded(_id, _name, msg.sender)
    log ProductUpdated(_id, msg.sender, "Created", block.timestamp)

@external
def transferProduct(_id: uint256, _newOwner: address, _newStatus: String[50]):
    """Chuyển sản phẩm sang chủ sở hữu mới"""
    assert self.products[_id].exists, "Product does not exist"
    assert msg.sender == self.products[_id].currentOwner or msg.sender == self.owner, "Not authorized"
    
    # Cập nhật thông tin
    self.products[_id].currentOwner = _newOwner
    self.products[_id].status = _newStatus
    
    log ProductUpdated(_id, _newOwner, _newStatus, block.timestamp)

@external
@view
def getProduct(_id: uint256) -> (uint256, String[100], address, String[50]):
    """Xem thông tin sản phẩm"""
    assert self.products[_id].exists, "Product does not exist"
    
    product: Product = self.products[_id]
    return (product.id, product.name, product.currentOwner, product.status)

@external
@view
def getProductOwner(_id: uint256) -> address:
    """Lấy chủ sở hữu hiện tại"""
    assert self.products[_id].exists, "Product does not exist"
    return self.products[_id].currentOwner

@external
@view
def getProductStatus(_id: uint256) -> String[50]:
    """Lấy trạng thái hiện tại"""
    assert self.products[_id].exists, "Product does not exist"
    return self.products[_id].status