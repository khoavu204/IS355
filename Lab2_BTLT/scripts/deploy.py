from ape import accounts, project, networks

def main():
    # Tải account alias "is355_" đã tạo trước đó
    dev = accounts.load("is355_")
    dev.set_autosign(True, passphrase="uit")  

    # Deploy smart contract
    contract = project.SimpleStorage.deploy(sender=dev)
    print(f"Deployed at {contract.address}")

    # Gọi store(42) để lưu giá trị 42
    tx = contract.store(42, sender=dev)
    print("Stored value 42")

    # Gọi retrieve() để đọc giá trị
    value = contract.retrieve.call()
    print(f"Retrieved value = {value}")
