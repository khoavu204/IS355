from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from web3 import Web3
from web3.contract import Contract


def load_abi() -> List[Dict[str, Any]]:
    """Lấy ABI từ artifact đã biên dịch của Ape để tránh tạo file JSON thủ công."""
    try:
        from ape import project  # type: ignore

        return project.DHR.contract_type.abi  # type: ignore[attr-defined]
    except Exception as exc:  # pragma: no cover
        raise RuntimeError("Không thể tải ABI cho DHR. Hãy đảm bảo hợp đồng đã được biên dịch bằng Ape.") from exc


@dataclass
class TxResult:
    tx_hash: str
    block_number: Optional[int]
    status: Optional[int]


class DHRBackend:
    def __init__(self, rpc_url: str, contract_address: str):
        self.w3 = Web3(Web3.HTTPProvider(rpc_url))
        if not self.w3.is_connected():  # pragma: no cover
            raise RuntimeError(f"Không thể kết nối tới RPC tại {rpc_url}")

        abi = load_abi()
        self.contract: Contract = self.w3.eth.contract(address=Web3.to_checksum_address(contract_address), abi=abi)

    # --- helper functions ---
    def _build_send(self, func, sender: str, private_key: Optional[str] = None) -> TxResult:
        """
        Gửi giao dịch. Nếu có private_key, ký cục bộ; ngược lại
        dựa vào tài khoản đã mở khóa trên node.
        """
        sender = Web3.to_checksum_address(sender)
        if private_key:
            nonce = self.w3.eth.get_transaction_count(sender)
            tx = func.build_transaction({
                "from": sender,
                "nonce": nonce,
                "gas": 1_000_000,
                "maxFeePerGas": self.w3.to_wei(2, "gwei"),
                "maxPriorityFeePerGas": self.w3.to_wei(1, "gwei"),
            })
            signed = self.w3.eth.account.sign_transaction(tx, private_key=private_key)
            tx_hash = self.w3.eth.send_raw_transaction(signed.rawTransaction)
        else:
            tx_hash = func.transact({"from": sender})

        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        return TxResult(tx_hash=tx_hash.hex(), block_number=receipt.blockNumber, status=getattr(receipt, "status", None))

    # --- các lệnh gọi hợp đồng ---
    def register_patient(self, sender: str, private_key: Optional[str] = None) -> TxResult:
        func = self.contract.functions.registerPatient()
        return self._build_send(func, sender, private_key)

    def register_doctor(self, sender: str, name: str, specialty: str, private_key: Optional[str] = None) -> TxResult:
        func = self.contract.functions.registerDoctor(name, specialty)
        return self._build_send(func, sender, private_key)

    def grant_access(self, sender_patient: str, doctor: str, private_key: Optional[str] = None) -> TxResult:
        func = self.contract.functions.grantAccess(Web3.to_checksum_address(doctor))
        return self._build_send(func, sender_patient, private_key)

    def revoke_access(self, sender_patient: str, doctor: str, private_key: Optional[str] = None) -> TxResult:
        func = self.contract.functions.revokeAccess(Web3.to_checksum_address(doctor))
        return self._build_send(func, sender_patient, private_key)

    def add_health_record(self, sender_patient: str, diagnosis: str, prescription: str, note: str, private_key: Optional[str] = None) -> TxResult:
        func = self.contract.functions.addHealthRecord(diagnosis, prescription, note)
        return self._build_send(func, sender_patient, private_key)

    def add_health_record_for(self, sender_doctor: str, patient: str, diagnosis: str, prescription: str, note: str, private_key: Optional[str] = None) -> TxResult:
        func = self.contract.functions.addHealthRecordFor(Web3.to_checksum_address(patient), diagnosis, prescription, note)
        return self._build_send(func, sender_doctor, private_key)

    def view_health_records(self, viewer: str, patient: str) -> List[Tuple[str, str, str, int, str]]:
        # call chỉ đọc, nhưng vẫn cung cấp from để tránh một số node từ chối lệnh gọi
        recs = self.contract.functions.viewHealthRecord(Web3.to_checksum_address(patient)).call({"from": Web3.to_checksum_address(viewer)})
        # recs là danh sách tuple khớp với struct
        # chuyển địa chỉ bytes sang checksum nếu cần
        normalized = []
        for rec in recs:
            diagnosis, prescription, note, ts, doctor = rec
            normalized.append((diagnosis, prescription, note, int(ts), Web3.to_checksum_address(doctor)))
        return normalized

    def get_record_count(self, patient: str) -> int:
        return int(self.contract.functions.getRecordCount(Web3.to_checksum_address(patient)).call())

    def get_record(self, patient: str, index: int) -> Tuple[str, str, str, int, str]:
        d, p, n, ts, doc = self.contract.functions.getRecord(Web3.to_checksum_address(patient), int(index)).call()
        return (d, p, n, int(ts), Web3.to_checksum_address(doc))
