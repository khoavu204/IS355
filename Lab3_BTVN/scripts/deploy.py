from ape import accounts, project


def main():
    """Triển khai hợp đồng DHR sử dụng tài khoản alias 'deployer'."""
    try:
        deployer = accounts.load("deployer")
    except Exception as exc:  # pragma: no cover
        raise RuntimeError("Hãy tạo alias 'deployer' trước: ape accounts generate deployer") from exc

    print(f"Đang triển khai DHR từ địa chỉ: {deployer.address}")
    contract = deployer.deploy(project.DHR)
    print(f"DHR đã được triển khai tại: {contract.address}")
    return contract
