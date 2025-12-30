"""
=============================================================================
SCRIPT TRIEN KHAI: Digital Character Collection (DCC) NFT
=============================================================================
Script nay dung de trien khai smart contract len blockchain (local hoac testnet)

Cach chay:
    ape run deploy              # Chay tren mang local
    ape run deploy --network ethereum:sepolia  # Chay tren Sepolia testnet
=============================================================================
"""

from ape import accounts, project


def main():
    """
    Ham main - Diem bat dau cua script trien khai
    """
    # Lay tai khoan de trien khai (su dung tai khoan test mac dinh)
    deployer = accounts.test_accounts[0]
    
    print("=" * 60)
    print("TRIEN KHAI DIGITAL CHARACTER COLLECTION (DCC) NFT")
    print("=" * 60)
    print(f"Dia chi deployer: {deployer.address}")
    print(f"Balance: {deployer.balance / 10**18} ETH")
    print("-" * 60)
    
    # Trien khai contract
    print("Dang trien khai contract...")
    nft = deployer.deploy(
        project.MyCollectibleNFT,
        "Digital Character Collection",      # Ten collection
        "DCC",                               # Ky hieu
        "https://school.edu.vn/nft-assets/"  # Base URI cho hinh anh
    )
    
    print("-" * 60)
    print("TRIEN KHAI THANH CONG!")
    print(f"Dia chi contract: {nft.address}")
    print(f"Ten collection: {nft.name()}")
    print(f"Ky hieu: {nft.symbol()}")
    print(f"Minter: {nft.minter()}")
    print("=" * 60)
    
    # Demo: Mint mot vai nhan vat mau
    print("\nDang mint cac nhan vat mau...")
    
    characters = [
        (1, "Cyber Warrior", "Mot chien binh so co kha nang pha ma CRY128"),
        (2, "Data Wizard", "Phu thuy du lieu voi phep thuat SQL manh me"),
        (3, "AI Explorer", "Nha tham hiem tri tue nhan tao"),
        (4, "Blockchain Guardian", "Nguoi bao ve chuoi khoi bat kha xam pham"),
    ]
    
    for token_id, name, description in characters:
        nft.mint(
            deployer.address,  # Mint cho deployer
            token_id,
            name,
            description,
            sender=deployer
        )
        print(f"  [OK] Da mint: {name} (Token ID: {token_id})")
    
    print("-" * 60)
    print(f"Tong so NFT da mint: {nft.totalSupply()}")
    print("=" * 60)
    
    # Hien thi metadata cua token dau tien
    print("\nMetadata mau (Token ID: 1):")
    print(nft.tokenURI(1))
    print("=" * 60)
    
    return nft


if __name__ == "__main__":
    main()
