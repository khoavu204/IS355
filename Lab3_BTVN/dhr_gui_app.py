import sys
from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from scripts.dhr_backend import DHRBackend, TxResult


class LoginPanel(QWidget):
    def __init__(self, on_connect):
        super().__init__()
        self.on_connect = on_connect

        self.rpc_input = QLineEdit("http://127.0.0.1:8545")
        self.contract_input = QLineEdit("")
        self.address_input = QLineEdit("")
        self.privkey_input = QLineEdit("")
        self.privkey_input.setEchoMode(QLineEdit.Password)
        self.role_combo = QComboBox()
        self.role_combo.addItems(["Bệnh nhân", "Bác sĩ"])

        connect_btn = QPushButton("Kết nối")
        connect_btn.clicked.connect(self._connect)

        form = QFormLayout()
        form.addRow("RPC URL", self.rpc_input)
        form.addRow("Địa chỉ Hợp đồng", self.contract_input)
        form.addRow("Địa chỉ của bạn", self.address_input)
        form.addRow("Private Key (tùy chọn)", self.privkey_input)
        form.addRow("Vai trò", self.role_combo)
        form.addRow(connect_btn)

        self.setLayout(form)

    def _connect(self):
        role_map = {"Bệnh nhân": "patient", "Bác sĩ": "doctor"}
        self.on_connect(
            self.rpc_input.text().strip(),
            self.contract_input.text().strip(),
            self.address_input.text().strip(),
            role_map.get(self.role_combo.currentText(), "patient"),
            self.privkey_input.text().strip() or None,
        )


class RecordsPanel(QWidget):
    def __init__(self, get_ctx, set_tx):
        super().__init__()
        self.get_ctx = get_ctx
        self.set_tx = set_tx

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["Chẩn đoán", "Đơn thuốc", "Ghi chú", "Thời gian", "Bác sĩ"])

        self.diagnosis = QLineEdit()
        self.prescription = QTextEdit()
        self.note = QTextEdit()
        self.target_patient = QLineEdit()
        self.target_patient.setPlaceholderText("Địa chỉ bệnh nhân (cho bác sĩ)")

        add_btn = QPushButton("Thêm Hồ sơ")
        add_btn.clicked.connect(self.add_record)

        refresh_btn = QPushButton("Làm mới")
        refresh_btn.clicked.connect(self.refresh)

        form = QFormLayout()
        form.addRow("Chẩn đoán", self.diagnosis)
        form.addRow("Đơn thuốc", self.prescription)
        form.addRow("Ghi chú", self.note)
        form.addRow("Bệnh nhân (nếu là Bác sĩ)", self.target_patient)
        form.addRow(add_btn)

        layout = QVBoxLayout()
        layout.addLayout(form)
        layout.addWidget(refresh_btn)
        layout.addWidget(self.table)
        self.setLayout(layout)

    def add_record(self):
        ctx = self.get_ctx()
        if not ctx["backend"]:
            return
        backend: DHRBackend = ctx["backend"]
        diagnosis = self.diagnosis.text().strip()
        prescription = self.prescription.toPlainText().strip()
        note = self.note.toPlainText().strip()
        if ctx["role"] == "patient":
            res = backend.add_health_record(ctx["address"], diagnosis, prescription, note, ctx["privkey"])  # type: ignore[arg-type]
        else:
            patient = self.target_patient.text().strip()
            res = backend.add_health_record_for(ctx["address"], patient, diagnosis, prescription, note, ctx["privkey"])  # type: ignore[arg-type]
        self.set_tx(res)
        self.refresh()

    def refresh(self):
        ctx = self.get_ctx()
        if not ctx["backend"]:
            return
        backend: DHRBackend = ctx["backend"]
        patient = ctx["address"] if ctx["role"] == "patient" else self.target_patient.text().strip() or ctx["address"]
        try:
            recs = backend.view_health_records(ctx["address"], patient)
        except Exception:
            recs = []
        self.table.setRowCount(len(recs))
        for r, rec in enumerate(recs):
            d, p, n, ts, doc = rec
            for c, val in enumerate([d, p, n, str(ts), doc]):
                self.table.setItem(r, c, QTableWidgetItem(val))


class AccessPanel(QWidget):
    def __init__(self, get_ctx, set_tx):
        super().__init__()
        self.get_ctx = get_ctx
        self.set_tx = set_tx

        self.doctor_addr = QLineEdit()
        grant_btn = QPushButton("Cấp quyền Đọc/Ghi")
        revoke_btn = QPushButton("Thu hồi quyền")
        grant_btn.clicked.connect(self.grant)
        revoke_btn.clicked.connect(self.revoke)

        form = QFormLayout()
        form.addRow("Địa chỉ Bác sĩ", self.doctor_addr)
        form.addRow(grant_btn)
        form.addRow(revoke_btn)
        self.setLayout(form)

    def grant(self):
        ctx = self.get_ctx()
        if not ctx["backend"]:
            return
        res = ctx["backend"].grant_access(ctx["address"], self.doctor_addr.text().strip(), ctx["privkey"])  # type: ignore[arg-type]
        self.set_tx(res)

    def revoke(self):
        ctx = self.get_ctx()
        if not ctx["backend"]:
            return
        res = ctx["backend"].revoke_access(ctx["address"], self.doctor_addr.text().strip(), ctx["privkey"])  # type: ignore[arg-type]
        self.set_tx(res)


class ActivityLogPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.info = QLabel("Sử dụng nút Làm mới trong tab Hồ sơ; streaming event là tính năng tùy chọn trong demo này.")
        layout = QVBoxLayout()
        layout.addWidget(self.info)
        self.setLayout(layout)


class TxStatusPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.hash_label = QLabel("Hash: -")
        self.block_label = QLabel("Block: -")
        self.status_label = QLabel("Trạng thái: -")

        layout = QFormLayout()
        layout.addRow("Tx Hash", self.hash_label)
        layout.addRow("Block", self.block_label)
        layout.addRow("Trạng thái", self.status_label)
        self.setLayout(layout)

    def set_tx(self, res: Optional[TxResult]):
        if not res:
            return
        self.hash_label.setText(res.tx_hash)
        self.block_label.setText(str(res.block_number))
        self.status_label.setText(str(res.status))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DHR-DApp - Quản lý Hồ sơ Sức khỏe Điện tử")

        self.backend: Optional[DHRBackend] = None
        self.current_address: str = ""
        self.role: str = "patient"
        self.privkey: Optional[str] = None

        self.tabs = QTabWidget()
        self.login = LoginPanel(self.on_connect)
        self.tx_panel = TxStatusPanel()
        self.records = RecordsPanel(self.get_ctx, self.tx_panel.set_tx)
        self.access = AccessPanel(self.get_ctx, self.tx_panel.set_tx)
        self.activity = ActivityLogPanel()

        self.tabs.addTab(self.login, "Đăng nhập")
        self.tabs.addTab(self.records, "Hồ sơ Sức khỏe")
        self.tabs.addTab(self.access, "Phân quyền")
        self.tabs.addTab(self.activity, "Nhật ký Hoạt động")
        self.tabs.addTab(self.tx_panel, "Trạng thái Giao dịch")

        self.setCentralWidget(self.tabs)

    def get_ctx(self):
        return {
            "backend": self.backend,
            "address": self.current_address,
            "role": self.role,
            "privkey": self.privkey,
        }

    def on_connect(self, rpc_url: str, contract: str, address: str, role: str, privkey: Optional[str]):
        self.backend = DHRBackend(rpc_url, contract)
        self.current_address = address
        self.role = role
        self.privkey = privkey
        role_vn = "Bệnh nhân" if role == "patient" else "Bác sĩ"
        self.statusBar().showMessage(f"Đã kết nối. Vai trò={role_vn}, Địa chỉ={address}")


def main():
    app = QApplication(sys.argv)
    win = MainWindow()
    win.resize(1000, 700)
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
