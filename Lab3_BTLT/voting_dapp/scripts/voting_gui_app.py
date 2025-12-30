from ape import accounts, project
import sys
from PySide6 import QtWidgets, QtCore

class VotingWidget(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Voting Blockchain App")

        self.label = QtWidgets.QLabel("Voting Blockchain App")
        self.combobox = QtWidgets.QComboBox()
        self.button = QtWidgets.QPushButton("Vote")

        layout = QtWidgets.QVBoxLayout()
        layout.addWidget(self.label)
        layout.addWidget(self.combobox)
        layout.addWidget(self.button)
        self.setLayout(layout)

        self.button.clicked.connect(self.button_on_clicked)

    @QtCore.Slot()
    def button_on_clicked(self):
        proposal = self.combobox.currentText()
        index = self.combobox.currentIndex()
        print(f"The selected proposal is '{proposal}'")
        print(f"The selected index is {index}")


        password = "uit"  
        address = "0x4EC56799B25Ca3D4e296c230A8AfDa8ee38F0641"
        voter_account = "voter3"

        voter = accounts.load(voter_account)
        voter.set_autosign(True, passphrase=password)

        contract = project.VotingApp.at(address)
        tx = contract.vote(index, sender=voter)
        print(f"Transaction sent: {tx.txn_hash}")

def main():
    voting_app_address = "0x4EC56799B25Ca3D4e296c230A8AfDa8ee38F0641"  # Địa chỉ contract đã deploy
    contract = project.VotingApp.at(voting_app_address)
    amount_proposals = contract.amountProposals()

    app = QtWidgets.QApplication([])

    widget = VotingWidget()
    widget.show()

    # Thêm danh sách proposal vào combobox
    for i in range(amount_proposals):
        proposal_name = contract.proposals(i).name
        widget.combobox.addItem(proposal_name)

    sys.exit(app.exec())
