from ape import accounts, project

def main():
    password = "uit"
    chairperson = accounts.load("chairperson")  
    chairperson.set_autosign(True, passphrase=password)

    address = "0x4EC56799B25Ca3D4e296c230A8AfDa8ee38F0641"  # địa chỉ contract hiện tại
    contract = project.VotingApp.at(address)

    # Thêm proposal mới
    contract.addProposal("Beach", sender=chairperson)
    contract.addProposal("Mountain", sender=chairperson)
    contract.addProposal("City", sender=chairperson)

    print("Đã thêm 3 proposal thành công.")
