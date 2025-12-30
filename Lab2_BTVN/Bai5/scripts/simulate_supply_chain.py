from ape import accounts, Contract
import time

def print_separator():
    print("\n" + "="*70 + "\n")

def print_product_info(contract, product_id):
    """In thông tin sản phẩm"""
    try:
        id, name, owner, status = contract.getProduct(product_id)
        print(f"   Product ID: {id}")
        print(f"   Name: {name}")
        print(f"   Current Owner: {owner}")
        print(f"   Status: {status}")
    except Exception as e:
        print(f"  Error: {e}")

def main():
    # Nhập địa chỉ contract
    contract_address = input("Nhập địa chỉ contract đã deploy: ")
    supply_chain = Contract(contract_address)
    
    print_separator()
    print("  HỆ THỐNG QUẢN LÝ CHUỖI CUNG ỨNG NÔNG SẢN")
    print_separator()
    
    # Load các tài khoản
    manager = accounts.load("bai4")
    
    # Tạo hoặc load các tài khoản khác
    print("Cần 3 tài khoản: Nông dân, Kho lạnh, Siêu thị")
    print("\nNhập thông tin các tài khoản:")
    
    # Tài khoản nông dân
    farmer_address = input("Địa chỉ nông dân (hoặc Enter để dùng account test): ").strip()
    if not farmer_address:
        # Tạo account test từ Geth
        farmer_address = "0x" + "1" * 40  # Placeholder
        print(f"Sử dụng địa chỉ test: {farmer_address}")
    
    # Tài khoản kho lạnh
    warehouse_address = input("Địa chỉ kho lạnh (hoặc Enter để dùng account test): ").strip()
    if not warehouse_address:
        warehouse_address = "0x" + "2" * 40
        print(f"Sử dụng địa chỉ test: {warehouse_address}")
    
    # Tài khoản siêu thị
    market_address = input("Địa chỉ siêu thị (hoặc Enter để dùng account test): ").strip()
    if not market_address:
        market_address = "0x" + "3" * 40
        print(f"Sử dụng địa chỉ test: {market_address}")
    
    print_separator()
    
    # BƯỚC 1: Người quản lý thêm sản phẩm
    print(" BƯỚC 1: Thêm sản phẩm vào hệ thống")
    print("-" * 70)
    
    product_id = 1
    product_name = "Rau cải sạch"
    
    try:
        tx = supply_chain.addProduct(product_id, product_name, sender=manager)
        print(f"   Đã thêm sản phẩm: {product_name}")
        print(f"   Transaction hash: {tx.txn_hash}")
        print(f"   Gas used: {tx.gas_used}")
        
        time.sleep(1)  # Đợi block được mine
        
        print("\n📊 Thông tin sản phẩm sau khi tạo:")
        print_product_info(supply_chain, product_id)
        
    except Exception as e:
        print(f"  Lỗi khi thêm sản phẩm: {e}")
        return
    
    print_separator()
    
    # BƯỚC 2: Chuyển từ quản lý sang nông dân
    print("  BƯỚC 2: Chuyển sản phẩm đến nông dân")
    print("-" * 70)
    
    try:
        tx = supply_chain.transferProduct(
            product_id,
            farmer_address,
            "At Farmer - Ready to harvest",
            sender=manager
        )
        print(f"   Đã chuyển đến nông dân: {farmer_address}")
        print(f"   Transaction hash: {tx.txn_hash}")
        print(f"   Gas used: {tx.gas_used}")
        
        time.sleep(1)
        
        print("\n📊 Thông tin sản phẩm:")
        print_product_info(supply_chain, product_id)
        
    except Exception as e:
        print(f"  Lỗi khi chuyển đến nông dân: {e}")
        return
    
    print_separator()
    
    # BƯỚC 3: Chuyển từ nông dân sang kho lạnh
    print("  BƯỚC 3: Chuyển sản phẩm đến kho lạnh")
    print("-" * 70)
    
    try:
        # Nông dân chuyển (giả sử manager có quyền chuyển thay)
        tx = supply_chain.transferProduct(
            product_id,
            warehouse_address,
            "In Cold Storage",
            sender=manager
        )
        print(f"Đã chuyển đến kho lạnh: {warehouse_address}")
        print(f"   Transaction hash: {tx.txn_hash}")
        print(f"   Gas used: {tx.gas_used}")
        
        time.sleep(1)
        
        print("\nThông tin sản phẩm:")
        print_product_info(supply_chain, product_id)
        
    except Exception as e:
        print(f"Lỗi khi chuyển đến kho lạnh: {e}")
        return
    
    print_separator()
    
    # BƯỚC 4: Chuyển từ kho lạnh sang siêu thị
    print("  BƯỚC 4: Chuyển sản phẩm đến siêu thị")
    print("-" * 70)
    
    try:
        tx = supply_chain.transferProduct(
            product_id,
            market_address,
            "At Supermarket - Ready for sale",
            sender=manager
        )
        print(f"Đã chuyển đến siêu thị: {market_address}")
        print(f"Transaction hash: {tx.txn_hash}")
        print(f"Gas used: {tx.gas_used}")
        
        time.sleep(1)
        
        print("\nThông tin sản phẩm cuối cùng:")
        print_product_info(supply_chain, product_id)
        
    except Exception as e:
        print(f"Lỗi khi chuyển đến siêu thị: {e}")
        return
    
    print_separator()
    print("HOÀN THÀNH CHUỖI CUNG ỨNG")
    print_separator()
