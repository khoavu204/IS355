from ape import accounts, project

def main():
    password = "uit"   # đúng pass khi load chairperson
    address = "0x4EC56799B25Ca3D4e296c230A8AfDa8ee38F0641"  # địa chỉ contract bạn đã deploy

    chairperson = accounts.load("chairperson")
    chairperson.set_autosign(True, passphrase=password)
    contract = project.VotingApp.at(address)

    # Các voter đã tạo sẵn
    voter1 = accounts.load("voter1").address
    voter2 = accounts.load("voter2").address
    voter3 = accounts.load("voter3").address

    contract.giveRightToVote(voter1, 1, sender=chairperson)
    contract.giveRightToVote(voter2, 1, sender=chairperson)
    contract.giveRightToVote(voter3, 1, sender=chairperson)

    print("Cấp quyền bỏ phiếu thành công cho voter1, voter2, voter3")
