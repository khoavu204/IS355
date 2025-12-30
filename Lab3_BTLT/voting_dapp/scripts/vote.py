from ape import accounts, project
import os

def main():
    # Thông tin cần thay đổi theo thực tế
    password = "uit"  # passphrase bạn đã đặt khi tạo tài khoản
    address = "0x4EC56799B25Ca3D4e296c230A8AfDa8ee38F0641"  # contract mới nhất

    # Dùng alias của voter (tùy lần chạy: voter1, voter2, voter3)
    voter_account = "voter2"  # <-- đổi thành voter2 hoặc voter3 để test

    # Đọc tài khoản voter
    voter = accounts.load(voter_account)
    voter.set_autosign(True, passphrase=password)

    # Kết nối tới contract
    contract = project.VotingApp.at(address)

    # Proposal index muốn vote (ví dụ: 0)
    proposal = 0

    # Gửi transaction vote
    tx = contract.vote(proposal, sender=voter)

    print(f"{voter_account} ({voter.address}) đã bỏ phiếu cho proposal {proposal}.")
    print(f"Tx hash: {tx.txn_hash}")
