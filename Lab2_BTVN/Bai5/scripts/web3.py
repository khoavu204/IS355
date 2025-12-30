from ape import Contract
from web3 import Web3

def main():
    contract_address = input("Nhập địa chỉ contract: ")
    product_id = int(input("Nhập ID sản phẩm cần tra cứu: "))
    
    contract = Contract(contract_address)
    
    print("\n" + "="*70)
    print(f" LỊCH SỬ HÀNH TRÌNH SẢN PHẨM #{product_id}")
    print("="*70 + "\n")
    
    # Lấy thông tin hiện tại
    try:
        id, name, owner, status = contract.getProduct(product_id)
        print(f" Tên sản phẩm: {name}")
        print(f" Chủ sở hữu hiện tại: {owner}")
        print(f" Trạng thái hiện tại: {status}")
    except Exception as e:
        print(f" Không tìm thấy sản phẩm: {e}")
        return
    
    print("\n" + "-"*70)
    print(" LỊCH SỬ CẬP NHẬT:")
    print("-"*70 + "\n")
    
    # Query events ProductUpdated
    try:
        # Lấy web3 provider
        w3 = contract.provider.web3
        
        # Lấy event signature
        event_filter = contract.ProductUpdated.range(0, "latest")
        
        events = list(event_filter)
        
        if not events:
            print("  Chưa có sự kiện nào được ghi lại")
            return
        
        # Filter events theo product ID
        product_events = [e for e in events if e.productId == product_id]
        
        if not product_events:
            print(f"  Không có lịch sử cho sản phẩm #{product_id}")
            return
        
        # In ra từng event
        for i, event in enumerate(product_events, 1):
            block = w3.eth.get_block(event.block_number)
            timestamp = block['timestamp']
            
            from datetime import datetime
            date_time = datetime.fromtimestamp(timestamp)
            
            print(f"   Bước {i}:")
            print(f"   Thời gian: {date_time.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"   Chủ sở hữu mới: {event.newOwner}")
            print(f"   Trạng thái: {event.newStatus}")
            print(f"   Block: #{event.block_number}")
            print(f"   Transaction: {event.transaction_hash.hex()}")
            print()
        
        print("="*70)
        print(f"Tổng cộng: {len(product_events)} lần cập nhật")
        print("="*70)
        
    except Exception as e:
        print(f"Lỗi khi truy vấn events: {e}")
  