from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import serialization

# File key
PUBLIC_KEY_FILE = "ty.pub"

# Thông điệp bị Tèo sửa
FAKE_MESSAGE = b"Ty hates cats"

# Chữ ký do Tý tạo

SIGNATURE = bytes.fromhex("1bf2460b1a40e0ae7c0bfb53d0804c1196e62106bef8201b08271c49389332b4058b3c00003778c5b547ee02292ffe448ad1804cc80e37c3095f844661ff221b15708972911cea41073df956cbc6383e6ab2cd3567c1a3bc8be020e3e2e4afcaeac8f96ec7a7aa34278e90ce98b6e2aec832d7b1291bf21709373a9c320efc1f")
# Tải khóa công khai
with open(PUBLIC_KEY_FILE, "rb") as key_file:
    public_key = serialization.load_pem_public_key(
        key_file.read(),
        backend=default_backend()
    )

# Thử verify với thông điệp bị sửa
print("Thông điệp giả:", FAKE_MESSAGE.decode())
try:
    public_key.verify(
        SIGNATURE,
        FAKE_MESSAGE,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )
    print(">> Xác thực thành công với thông điệp giả!")
except Exception:
    print(">> Xác thực thất bại vì thông điệp đã bị thay đổi.")
