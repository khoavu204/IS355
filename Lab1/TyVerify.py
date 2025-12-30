from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization

# Cấu hình
PRIVATE_KEY_FILE = "ty.pem"
PUBLIC_KEY_FILE = "ty.pub"
MESSAGE = b"Ty likes cat"

# Tải private key từ file PEM (do Tý tạo bằng OpenSSL)
with open(PRIVATE_KEY_FILE, "rb") as key_file:
    private_key = serialization.load_pem_private_key(
        key_file.read(),
        password=None,
        backend=default_backend()
    )

# Ký thông điệp
signature = private_key.sign(
    MESSAGE,
    padding.PSS(
        mgf=padding.MGF1(hashes.SHA256()),
        salt_length=padding.PSS.MAX_LENGTH
    ),
    hashes.SHA256()
)

print("Thông điệp gốc:", MESSAGE.decode())
print("Chữ ký (hex):", signature.hex())


# Tải public key của Tý
with open(PUBLIC_KEY_FILE, "rb") as key_file:
    public_key = serialization.load_pem_public_key(
        key_file.read(),
        backend=default_backend()
    )
# Xác minh chữ ký
try:
    public_key.verify(
        signature,
        MESSAGE,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )
    print("Đây chính là chữ ký của Tý, thông điệp chưa bị sửa.")
except Exception:
    print("Chữ ký không hợp lệ hoặc thông điệp đã bị thay đổi.")
