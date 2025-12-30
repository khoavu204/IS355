"""
=============================================================================
TEST FILE: Digital Character Collection (DCC) NFT
=============================================================================
File này chứa các test case để kiểm thử smart contract MyCollectibleNFT.vy
Kiểm thử đầy đủ các chức năng: mint, burn, transfer, approve, metadata

Cách chạy:
    ape test -v
    ape test tests/test_MyCollectibleNFT.py -v
=============================================================================
"""

import pytest
from ape import accounts, project


# ============================================
# FIXTURES - Thiết lập môi trường test
# ============================================
# Fixtures là các hàm đặc biệt trong pytest, cung cấp dữ liệu/đối tượng 
# được sử dụng lặp lại trong nhiều test case

@pytest.fixture
def deployer(accounts):
    """
    Fixture: Tài khoản triển khai contract (cũng là minter)
    accounts[0] là tài khoản mặc định đầu tiên trong Ape
    """
    return accounts[0]


@pytest.fixture
def user1(accounts):
    """
    Fixture: Tài khoản người dùng 1 - Dùng để test các chức năng NFT
    """
    return accounts[1]


@pytest.fixture
def user2(accounts):
    """
    Fixture: Tài khoản người dùng 2 - Dùng để test chuyển nhượng
    """
    return accounts[2]


@pytest.fixture
def operator(accounts):
    """
    Fixture: Tài khoản operator - Dùng để test ủy quyền quản lý tất cả NFT
    """
    return accounts[3]


@pytest.fixture
def nft_contract(deployer, project):
    """
    Fixture: Triển khai contract NFT trước mỗi test
    
    Tham số khởi tạo:
    - name: "Digital Character Collection" - Tên bộ sưu tập
    - symbol: "DCC" - Ký hiệu token
    - baseURI: URL cơ sở cho hình ảnh nhân vật
    """
    contract = deployer.deploy(
        project.MyCollectibleNFT,
        "Digital Character Collection",      # _name
        "DCC",                               # _symbol
        "https://school.edu.vn/nft-assets/"  # _baseURI
    )
    return contract


# ============================================
# TEST DEPLOYMENT - Kiểm tra triển khai contract
# ============================================
# Các test này đảm bảo contract được khởi tạo đúng với các giá trị ban đầu

class TestDeployment:
    """
    Test class: Kiểm tra các thông tin cơ bản sau khi triển khai contract
    """
    
    def test_contract_name(self, nft_contract):
        """
        Test 1: Kiểm tra tên collection được set đúng
        """
        assert nft_contract.name() == "Digital Character Collection"
    
    def test_contract_symbol(self, nft_contract):
        """
        Test 2: Kiểm tra ký hiệu token được set đúng
        """
        assert nft_contract.symbol() == "DCC"
    
    def test_minter_is_deployer(self, nft_contract, deployer):
        """
        Test 3: Kiểm tra minter chính là người triển khai contract
        Điều này quan trọng vì chỉ minter mới có quyền mint NFT mới
        """
        assert nft_contract.minter() == deployer.address
    
    def test_initial_total_supply(self, nft_contract):
        """
        Test 4: Kiểm tra tổng cung ban đầu = 0 (chưa có NFT nào được mint)
        """
        assert nft_contract.totalSupply() == 0
    
    def test_base_uri(self, nft_contract):
        """
        Test 5: Kiểm tra baseURI được set đúng
        """
        assert nft_contract.baseURI() == "https://school.edu.vn/nft-assets/"


# ============================================
# TEST MINT - Kiểm tra chức năng đúc NFT
# ============================================
# Đây là chức năng cốt lõi để tạo nhân vật mới trong hệ thống

class TestMint:
    """
    Test class: Kiểm tra chức năng mint NFT
    """
    
    def test_mint_success(self, nft_contract, deployer, user1):
        """
        Test 1: Mint thành công một nhân vật mới
        
        Kịch bản:
        - Minter (deployer) tạo nhân vật "Cyber Warrior" cho user1
        - Kiểm tra owner, balance, totalSupply và metadata
        """
        token_id = 1
        name = "Cyber Warrior"
        description = "Một chiến binh số có khả năng phá mã CRY128"
        
        # Thực hiện mint
        nft_contract.mint(
            user1.address,
            token_id,
            name,
            description,
            sender=deployer
        )
        
        # Kiểm tra owner của token
        assert nft_contract.ownerOf(token_id) == user1.address
        
        # Kiểm tra balance của user1 tăng lên 1
        assert nft_contract.balanceOf(user1.address) == 1
        
        # Kiểm tra total supply tăng lên 1
        assert nft_contract.totalSupply() == 1
        
        # Kiểm tra metadata được lưu đúng
        assert nft_contract.getCharacterName(token_id) == name
        assert nft_contract.getCharacterDescription(token_id) == description
    
    def test_mint_multiple_characters(self, nft_contract, deployer, user1):
        """
        Test 2: Mint nhiều nhân vật khác nhau
        
        Kịch bản:
        - Mint 4 nhân vật với các tên và mô tả khác nhau cho user1
        - Kiểm tra tất cả đều được tạo đúng
        """
        # Danh sách các nhân vật cần tạo
        characters = [
            (1, "Cyber Warrior", "Một chiến binh số thiện chiến"),
            (2, "Data Wizard", "Phù thủy dữ liệu với phép thuật SQL"),
            (3, "AI Explorer", "Nhà thám hiểm trí tuệ nhân tạo"),
            (4, "Blockchain Guardian", "Người bảo vệ chuỗi khối")
        ]
        
        # Mint từng nhân vật
        for token_id, name, desc in characters:
            nft_contract.mint(user1.address, token_id, name, desc, sender=deployer)
        
        # Kiểm tra balance = 4
        assert nft_contract.balanceOf(user1.address) == 4
        assert nft_contract.totalSupply() == 4
        
        # Kiểm tra metadata của từng nhân vật
        for token_id, name, desc in characters:
            assert nft_contract.getCharacterName(token_id) == name
            assert nft_contract.ownerOf(token_id) == user1.address
    
    def test_mint_only_minter(self, nft_contract, user1, user2):
        """
        Test 3: Chỉ minter mới được mint - Người khác bị từ chối
        
        Kịch bản:
        - user1 (không phải minter) cố gắng mint -> Phải thất bại
        """
        with pytest.raises(Exception) as excinfo:
            nft_contract.mint(
                user2.address,
                1,
                "Fake Character",
                "Nhân vật giả mạo",
                sender=user1  # user1 không phải minter
            )
        # Kiểm tra thông báo lỗi
        assert "caller is not the minter" in str(excinfo.value)
    
    def test_mint_duplicate_token_id(self, nft_contract, deployer, user1):
        """
        Test 4: Không thể mint token ID đã tồn tại
        
        Kịch bản:
        - Mint token ID = 1 lần đầu -> Thành công
        - Mint lại token ID = 1 -> Phải thất bại
        """
        # Mint lần đầu - thành công
        nft_contract.mint(user1.address, 1, "Char 1", "Desc 1", sender=deployer)
        
        # Mint lại cùng token ID -> lỗi
        with pytest.raises(Exception) as excinfo:
            nft_contract.mint(user1.address, 1, "Char 2", "Desc 2", sender=deployer)
        assert "already minted" in str(excinfo.value)
    
    def test_mint_to_zero_address(self, nft_contract, deployer):
        """
        Test 5: Không thể mint đến địa chỉ 0x0 (địa chỉ rỗng)
        
        Kịch bản:
        - Cố mint đến địa chỉ 0x0 -> Phải thất bại
        """
        zero_address = "0x0000000000000000000000000000000000000000"
        with pytest.raises(Exception) as excinfo:
            nft_contract.mint(zero_address, 1, "Char", "Desc", sender=deployer)
        assert "mint to zero address" in str(excinfo.value)


# ============================================
# TEST METADATA - Kiểm tra thông tin nhân vật
# ============================================
# Metadata là thông tin mô tả nhân vật, quan trọng cho việc hiển thị trong game

class TestMetadata:
    """
    Test class: Kiểm tra chức năng truy vấn metadata
    """
    
    def test_token_uri_format(self, nft_contract, deployer, user1):
        """
        Test 1: tokenURI trả về đúng định dạng JSON
        
        Kịch bản:
        - Mint một nhân vật
        - Gọi tokenURI() và kiểm tra format JSON
        """
        token_id = 1
        name = "Cyber Warrior"
        description = "Một chiến binh số"
        
        nft_contract.mint(user1.address, token_id, name, description, sender=deployer)
        
        # Lấy tokenURI
        uri = nft_contract.tokenURI(token_id)
        
        # Kiểm tra URI chứa các thông tin cần thiết
        assert name in uri
        assert description in uri
        assert "image" in uri
        assert "name" in uri
    
    def test_token_uri_nonexistent(self, nft_contract):
        """
        Test 2: Truy vấn tokenURI của token không tồn tại phải thất bại
        """
        with pytest.raises(Exception) as excinfo:
            nft_contract.tokenURI(999)  # Token 999 chưa được mint
        assert "nonexistent token" in str(excinfo.value)
    
    def test_get_character_info(self, nft_contract, deployer, user1):
        """
        Test 3: Lấy thông tin nhân vật riêng lẻ (name và description)
        """
        token_id = 1
        name = "AI Explorer"
        description = "Nhà thám hiểm AI với khả năng machine learning"
        
        nft_contract.mint(user1.address, token_id, name, description, sender=deployer)
        
        # Kiểm tra getter functions
        assert nft_contract.getCharacterName(token_id) == name
        assert nft_contract.getCharacterDescription(token_id) == description
    
    def test_exists_function(self, nft_contract, deployer, user1):
        """
        Test 4: Hàm exists() kiểm tra token có tồn tại không
        """
        # Trước khi mint: token không tồn tại
        assert nft_contract.exists(1) == False
        
        # Sau khi mint: token tồn tại
        nft_contract.mint(user1.address, 1, "Char", "Desc", sender=deployer)
        assert nft_contract.exists(1) == True
        assert nft_contract.exists(2) == False  # Token 2 vẫn chưa tồn tại


# ============================================
# TEST TRANSFER - Kiểm tra chức năng chuyển nhượng
# ============================================
# Cho phép người chơi trao đổi, mua bán nhân vật với nhau

class TestTransfer:
    """
    Test class: Kiểm tra chức năng chuyển nhượng NFT
    """
    
    def test_transfer_from_owner(self, nft_contract, deployer, user1, user2):
        """
        Test 1: Chủ sở hữu chuyển NFT thành công
        
        Kịch bản:
        - user1 sở hữu token 1
        - user1 chuyển token 1 cho user2
        """
        token_id = 1
        nft_contract.mint(user1.address, token_id, "Char", "Desc", sender=deployer)
        
        # User1 chuyển cho User2
        nft_contract.transferFrom(
            user1.address,
            user2.address,
            token_id,
            sender=user1
        )
        
        # Kiểm tra owner mới là user2
        assert nft_contract.ownerOf(token_id) == user2.address
        
        # Kiểm tra balance thay đổi
        assert nft_contract.balanceOf(user1.address) == 0
        assert nft_contract.balanceOf(user2.address) == 1
    
    def test_transfer_not_owner(self, nft_contract, deployer, user1, user2):
        """
        Test 2: Người không phải owner không thể chuyển NFT
        
        Kịch bản:
        - user1 sở hữu token 1
        - user2 cố chuyển token 1 -> Phải thất bại
        """
        token_id = 1
        nft_contract.mint(user1.address, token_id, "Char", "Desc", sender=deployer)
        
        # User2 cố chuyển token của User1 -> lỗi
        with pytest.raises(Exception) as excinfo:
            nft_contract.transferFrom(
                user1.address,
                user2.address,
                token_id,
                sender=user2  # user2 không phải owner
            )
        assert "not owner nor approved" in str(excinfo.value)
    
    def test_transfer_to_zero_address(self, nft_contract, deployer, user1):
        """
        Test 3: Không thể chuyển đến địa chỉ 0x0
        """
        token_id = 1
        zero_address = "0x0000000000000000000000000000000000000000"
        nft_contract.mint(user1.address, token_id, "Char", "Desc", sender=deployer)
        
        with pytest.raises(Exception) as excinfo:
            nft_contract.transferFrom(
                user1.address,
                zero_address,
                token_id,
                sender=user1
            )
        assert "transfer to zero address" in str(excinfo.value)
    
    def test_transfer_preserves_metadata(self, nft_contract, deployer, user1, user2):
        """
        Test 4: Metadata không thay đổi sau khi chuyển nhượng
        
        Kịch bản:
        - Tạo nhân vật với metadata cụ thể
        - Chuyển nhượng
        - Kiểm tra metadata vẫn giữ nguyên
        """
        token_id = 1
        name = "Blockchain Guardian"
        description = "Người bảo vệ chuỗi khối"
        
        nft_contract.mint(user1.address, token_id, name, description, sender=deployer)
        nft_contract.transferFrom(user1.address, user2.address, token_id, sender=user1)
        
        # Metadata vẫn giữ nguyên sau khi chuyển
        assert nft_contract.getCharacterName(token_id) == name
        assert nft_contract.getCharacterDescription(token_id) == description


# ============================================
# TEST APPROVE - Kiểm tra chức năng ủy quyền
# ============================================
# Cho phép ủy quyền cho marketplace hoặc người khác quản lý NFT

class TestApprove:
    """
    Test class: Kiểm tra chức năng ủy quyền
    """
    
    def test_approve_single(self, nft_contract, deployer, user1, user2):
        """
        Test 1: Ủy quyền cho một địa chỉ quản lý một token cụ thể
        """
        token_id = 1
        nft_contract.mint(user1.address, token_id, "Char", "Desc", sender=deployer)
        
        # User1 ủy quyền cho User2
        nft_contract.approve(user2.address, token_id, sender=user1)
        
        # Kiểm tra approval
        assert nft_contract.getApproved(token_id) == user2.address
    
    def test_approved_can_transfer(self, nft_contract, deployer, user1, user2, operator):
        """
        Test 2: Người được ủy quyền có thể chuyển NFT
        
        Kịch bản:
        - user1 ủy quyền token 1 cho user2
        - user2 chuyển token 1 cho operator
        """
        token_id = 1
        nft_contract.mint(user1.address, token_id, "Char", "Desc", sender=deployer)
        
        # User1 ủy quyền cho User2
        nft_contract.approve(user2.address, token_id, sender=user1)
        
        # User2 (được ủy quyền) chuyển token cho operator
        nft_contract.transferFrom(
            user1.address,
            operator.address,
            token_id,
            sender=user2
        )
        
        # Kiểm tra owner mới là operator
        assert nft_contract.ownerOf(token_id) == operator.address
    
    def test_approve_not_owner(self, nft_contract, deployer, user1, user2, operator):
        """
        Test 3: Người không phải owner không thể ủy quyền
        """
        token_id = 1
        nft_contract.mint(user1.address, token_id, "Char", "Desc", sender=deployer)
        
        # User2 cố ủy quyền token của User1 -> lỗi
        with pytest.raises(Exception) as excinfo:
            nft_contract.approve(operator.address, token_id, sender=user2)
        assert "not owner nor approved" in str(excinfo.value)
    
    def test_set_approval_for_all(self, nft_contract, deployer, user1, operator):
        """
        Test 4: Ủy quyền quản lý TẤT CẢ NFT (setApprovalForAll)
        
        Kịch bản:
        - Mint nhiều token cho user1
        - user1 ủy quyền tất cả cho operator
        """
        # Mint nhiều token cho user1
        for i in range(1, 4):
            nft_contract.mint(user1.address, i, f"Char {i}", f"Desc {i}", sender=deployer)
        
        # User1 ủy quyền tất cả cho operator
        nft_contract.setApprovalForAll(operator.address, True, sender=user1)
        
        # Kiểm tra isApprovedForAll
        assert nft_contract.isApprovedForAll(user1.address, operator.address) == True
    
    def test_operator_can_transfer_all(self, nft_contract, deployer, user1, user2, operator):
        """
        Test 5: Operator có thể chuyển tất cả NFT của owner
        
        Kịch bản:
        - user1 có 2 token
        - user1 ủy quyền tất cả cho operator
        - operator chuyển cả 2 token cho user2
        """
        # Mint 2 token cho user1
        nft_contract.mint(user1.address, 1, "Char 1", "Desc 1", sender=deployer)
        nft_contract.mint(user1.address, 2, "Char 2", "Desc 2", sender=deployer)
        
        # User1 ủy quyền tất cả cho operator
        nft_contract.setApprovalForAll(operator.address, True, sender=user1)
        
        # Operator chuyển cả 2 token cho user2
        nft_contract.transferFrom(user1.address, user2.address, 1, sender=operator)
        nft_contract.transferFrom(user1.address, user2.address, 2, sender=operator)
        
        # Kiểm tra kết quả
        assert nft_contract.balanceOf(user1.address) == 0
        assert nft_contract.balanceOf(user2.address) == 2
    
    def test_revoke_approval_for_all(self, nft_contract, deployer, user1, operator):
        """
        Test 6: Hủy ủy quyền tất cả
        """
        # Ủy quyền
        nft_contract.setApprovalForAll(operator.address, True, sender=user1)
        assert nft_contract.isApprovedForAll(user1.address, operator.address) == True
        
        # Hủy ủy quyền
        nft_contract.setApprovalForAll(operator.address, False, sender=user1)
        assert nft_contract.isApprovedForAll(user1.address, operator.address) == False


# ============================================
# TEST BURN - Kiểm tra chức năng hủy NFT
# ============================================
# Cho phép xóa vĩnh viễn nhân vật khỏi hệ thống

class TestBurn:
    """
    Test class: Kiểm tra chức năng hủy NFT
    """
    
    def test_burn_by_owner(self, nft_contract, deployer, user1):
        """
        Test 1: Chủ sở hữu hủy NFT thành công
        
        Kịch bản:
        - user1 sở hữu token 1
        - user1 burn token 1
        - Kiểm tra token không còn tồn tại
        """
        token_id = 1
        nft_contract.mint(user1.address, token_id, "Char", "Desc", sender=deployer)
        
        # Kiểm tra trước khi burn
        assert nft_contract.exists(token_id) == True
        assert nft_contract.totalSupply() == 1
        
        # User1 burn token
        nft_contract.burn(token_id, sender=user1)
        
        # Kiểm tra sau khi burn
        assert nft_contract.exists(token_id) == False
        assert nft_contract.totalSupply() == 0
        assert nft_contract.balanceOf(user1.address) == 0
    
    def test_burn_clears_metadata(self, nft_contract, deployer, user1):
        """
        Test 2: Metadata bị xóa sau khi burn
        
        Kịch bản:
        - Tạo nhân vật với metadata
        - Burn token
        - Truy vấn metadata -> Lỗi (token không tồn tại)
        """
        token_id = 1
        nft_contract.mint(user1.address, token_id, "Cyber Warrior", "Mô tả", sender=deployer)
        
        # Burn token
        nft_contract.burn(token_id, sender=user1)
        
        # Truy vấn metadata của token đã burn -> lỗi
        with pytest.raises(Exception):
            nft_contract.getCharacterName(token_id)
    
    def test_burn_not_owner(self, nft_contract, deployer, user1, user2):
        """
        Test 3: Người không phải owner không thể burn
        """
        token_id = 1
        nft_contract.mint(user1.address, token_id, "Char", "Desc", sender=deployer)
        
        # User2 cố burn token của User1 -> lỗi
        with pytest.raises(Exception) as excinfo:
            nft_contract.burn(token_id, sender=user2)
        assert "not owner nor approved" in str(excinfo.value)
    
    def test_burn_by_approved(self, nft_contract, deployer, user1, user2):
        """
        Test 4: Người được ủy quyền có thể burn
        
        Kịch bản:
        - user1 ủy quyền token 1 cho user2
        - user2 burn token 1 -> Thành công
        """
        token_id = 1
        nft_contract.mint(user1.address, token_id, "Char", "Desc", sender=deployer)
        
        # User1 ủy quyền cho User2
        nft_contract.approve(user2.address, token_id, sender=user1)
        
        # User2 burn token
        nft_contract.burn(token_id, sender=user2)
        
        # Kiểm tra token đã bị burn
        assert nft_contract.exists(token_id) == False
    
    def test_burn_nonexistent(self, nft_contract, user1):
        """
        Test 5: Không thể burn token không tồn tại
        """
        with pytest.raises(Exception) as excinfo:
            nft_contract.burn(999, sender=user1)
        assert "nonexistent token" in str(excinfo.value)
    
    def test_burn_clears_approval(self, nft_contract, deployer, user1, user2):
        """
        Test 6: Approval bị xóa sau khi burn
        
        Kịch bản:
        - Tạo token và approve cho user2
        - Burn token
        - Mint lại cùng token ID
        - Approval cũ không còn hiệu lực
        """
        token_id = 1
        nft_contract.mint(user1.address, token_id, "Char", "Desc", sender=deployer)
        nft_contract.approve(user2.address, token_id, sender=user1)
        
        # Burn token
        nft_contract.burn(token_id, sender=user1)
        
        # Mint lại cùng token ID
        nft_contract.mint(user1.address, token_id, "New Char", "New Desc", sender=deployer)
        
        # Approval cũ không còn hiệu lực (địa chỉ 0x0)
        approved = nft_contract.getApproved(token_id)
        assert approved != user2.address


# ============================================
# TEST ERC-165 - Kiểm tra hỗ trợ interface
# ============================================
# ERC-165 cho phép contract khai báo các interface mà nó hỗ trợ

class TestERC165:
    """
    Test class: Kiểm tra ERC-165 supportsInterface
    """
    
    def test_supports_erc721(self, nft_contract):
        """
        Test 1: Contract hỗ trợ ERC-721 interface
        ERC-721 Interface ID: 0x80ac58cd
        """
        ERC721_INTERFACE_ID = bytes.fromhex("80ac58cd")
        assert nft_contract.supportsInterface(ERC721_INTERFACE_ID) == True
    
    def test_supports_erc165(self, nft_contract):
        """
        Test 2: Contract hỗ trợ ERC-165 interface
        ERC-165 Interface ID: 0x01ffc9a7
        """
        ERC165_INTERFACE_ID = bytes.fromhex("01ffc9a7")
        assert nft_contract.supportsInterface(ERC165_INTERFACE_ID) == True
    
    def test_not_supports_random(self, nft_contract):
        """
        Test 3: Contract không hỗ trợ interface ngẫu nhiên
        """
        RANDOM_INTERFACE_ID = bytes.fromhex("ffffffff")
        assert nft_contract.supportsInterface(RANDOM_INTERFACE_ID) == False


# ============================================
# TEST SCENARIOS - Kịch bản thực tế
# ============================================
# Mô phỏng các tình huống sử dụng thực tế trong game

class TestScenarios:
    """
    Test class: Các kịch bản sử dụng thực tế
    """
    
    def test_game_character_lifecycle(self, nft_contract, deployer, user1, user2):
        """
        Kịch bản 1: Vòng đời hoàn chỉnh của một nhân vật game
        
        1. Admin mint nhân vật cho người chơi mới
        2. Người chơi sử dụng nhân vật (giữ ownership)
        3. Người chơi bán/chuyển nhân vật cho người khác
        4. Người mua mới sở hữu nhân vật
        5. Người mua quyết định hủy nhân vật (xóa avatar cũ)
        """
        # Bước 1: Admin mint nhân vật "Cyber Warrior" cho user1
        token_id = 1
        nft_contract.mint(
            user1.address,
            token_id,
            "Cyber Warrior",
            "Nhân vật chiến binh với sức mạnh công nghệ",
            sender=deployer
        )
        assert nft_contract.ownerOf(token_id) == user1.address
        
        # Bước 2: Kiểm tra user1 đang sở hữu nhân vật
        assert nft_contract.balanceOf(user1.address) == 1
        
        # Bước 3: User1 chuyển nhân vật cho User2 (mô phỏng bán)
        nft_contract.transferFrom(
            user1.address,
            user2.address,
            token_id,
            sender=user1
        )
        
        # Bước 4: User2 là chủ mới của nhân vật
        assert nft_contract.ownerOf(token_id) == user2.address
        assert nft_contract.getCharacterName(token_id) == "Cyber Warrior"
        
        # Bước 5: User2 quyết định hủy nhân vật
        nft_contract.burn(token_id, sender=user2)
        assert nft_contract.exists(token_id) == False
    
    def test_marketplace_with_approval(self, nft_contract, deployer, user1, user2, operator):
        """
        Kịch bản 2: Marketplace sử dụng cơ chế ủy quyền
        
        1. Người bán (user1) đăng bán NFT trên marketplace
        2. Người bán ủy quyền cho marketplace (operator) quản lý NFT
        3. Người mua (user2) thanh toán (off-chain)
        4. Marketplace thực hiện chuyển NFT từ seller sang buyer
        """
        # Setup: Mint NFT cho người bán
        token_id = 1
        nft_contract.mint(
            user1.address, 
            token_id, 
            "Rare Item", 
            "Vật phẩm hiếm trong game", 
            sender=deployer
        )
        
        # Người bán ủy quyền cho marketplace
        nft_contract.approve(operator.address, token_id, sender=user1)
        
        # Marketplace (operator) thực hiện chuyển sau khi người mua thanh toán
        nft_contract.transferFrom(
            user1.address,
            user2.address,
            token_id,
            sender=operator  # Marketplace thay mặt người bán chuyển NFT
        )
        
        # Kiểm tra: user2 giờ là chủ sở hữu
        assert nft_contract.ownerOf(token_id) == user2.address
    
    def test_collection_with_multiple_owners(self, nft_contract, deployer, user1, user2, operator):
        """
        Kịch bản 3: Nhiều người sở hữu các nhân vật khác nhau trong bộ sưu tập
        
        Mô phỏng một guild game với nhiều thành viên, mỗi người sở hữu nhân vật riêng
        """
        # Mint nhân vật cho các user khác nhau
        nft_contract.mint(user1.address, 1, "Warrior", "Chiến binh cận chiến", sender=deployer)
        nft_contract.mint(user2.address, 2, "Mage", "Pháp sư phép thuật", sender=deployer)
        nft_contract.mint(operator.address, 3, "Archer", "Cung thủ tầm xa", sender=deployer)
        nft_contract.mint(user1.address, 4, "Healer", "Thầy thuốc hỗ trợ", sender=deployer)
        
        # Kiểm tra ownership
        assert nft_contract.balanceOf(user1.address) == 2  # 2 nhân vật
        assert nft_contract.balanceOf(user2.address) == 1  # 1 nhân vật
        assert nft_contract.balanceOf(operator.address) == 1  # 1 nhân vật
        assert nft_contract.totalSupply() == 4  # Tổng cộng 4 nhân vật
        
        # Kiểm tra từng nhân vật thuộc đúng người
        assert nft_contract.ownerOf(1) == user1.address
        assert nft_contract.ownerOf(2) == user2.address
        assert nft_contract.ownerOf(3) == operator.address
        assert nft_contract.ownerOf(4) == user1.address
