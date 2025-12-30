from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization

# Cấu hình
GENERATE_PRIVATE_KEY = False
DERIVE_PUBLIC_KEY_FROM_PRIVATE_KEY = False
PRIVATE_KEY_FILE = "ty.pem"
PUBLIC_KEY_FILE = "ty.pub"
MESSAGE = b"Ty hates cats"
# Tạo hoặc tải khóa riêng
if GENERATE_PRIVATE_KEY:
    # Tạo khóa riêng mới
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend()
    )
    # Lưu khóa riêng dưới dạng PEM
    pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )
    with open(PRIVATE_KEY_FILE, 'wb') as f:
        f.write(pem)
else:
    # Tải khóa riêng từ file
    with open(PRIVATE_KEY_FILE, "rb") as key_file:
        private_key = serialization.load_pem_private_key(
            key_file.read(),
            password=None,
            backend=default_backend()
        )

# Tạo hoặc tải khóa công khai
if DERIVE_PUBLIC_KEY_FROM_PRIVATE_KEY:
    # Lấy khóa công khai từ khóa riêng
    public_key = private_key.public_key()
else:
    # Tải khóa công khai từ file
    with open(PUBLIC_KEY_FILE, "rb") as key_file:
        public_key = serialization.load_pem_public_key(
            key_file.read(),
            backend=default_backend()
        )

# Ký số thông điệp
signature = private_key.sign(
    MESSAGE,
    padding.PSS(
        mgf=padding.MGF1(hashes.SHA256()),
        salt_length=padding.PSS.MAX_LENGTH
    ),
    hashes.SHA256()
)

# In chữ ký
print(signature)
print("Chữ ký (hex):", signature.hex())