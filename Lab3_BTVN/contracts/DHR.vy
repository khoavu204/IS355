# @version ^0.3.10

"""
Hợp đồng thông minh Quản lý Hồ sơ Sức khỏe Điện tử (DHR)

Vai trò:
- Bệnh nhân: Sở hữu dữ liệu y tế, có thể cấp/thu hồi quyền truy cập và thêm hồ sơ
- Bác sĩ: Tự đăng ký; có thể xem/thêm hồ sơ nếu được bệnh nhân cấp quyền

Cấu trúc dữ liệu theo yêu cầu:
- PatientRecord (triển khai dưới dạng HealthRecord)
- DoctorInfo
- AccessPermission

Hàm chính theo yêu cầu:
- registerPatient()
- registerDoctor(name, specialty)
- grantAccess(doctor)
- revokeAccess(doctor)
- addHealthRecord(diagnosis, prescription, note)
- viewHealthRecord(patient)

Hàm bổ trợ:
- addHealthRecordFor(patient, ...)  # cho phép bác sĩ thêm khi có quyền
- getRecordCount(patient)
- getRecord(patient, idx)

Ghi chú:
- Chuỗi bị giới hạn độ dài để kiểm soát gas.
- Số hồ sơ mỗi bệnh nhân giới hạn bởi MAX_RECORDS.
"""


MAX_DIAGNOSIS_LEN: constant(uint256) = 200
MAX_PRESCRIPTION_LEN: constant(uint256) = 500
MAX_NOTE_LEN: constant(uint256) = 500
MAX_NAME_LEN: constant(uint256) = 64
MAX_SPEC_LEN: constant(uint256) = 64
MAX_RECORDS: constant(uint256) = 100  # giới hạn số hồ sơ mỗi bệnh nhân


struct DoctorInfo:
    name: String[MAX_NAME_LEN]
    specialty: String[MAX_SPEC_LEN]
    registered: bool


struct HealthRecord:
    diagnosis: String[MAX_DIAGNOSIS_LEN]
    prescription: String[MAX_PRESCRIPTION_LEN]
    note: String[MAX_NOTE_LEN]
    timestamp: uint256
    doctor: address


struct AccessPermission:
    canRead: bool
    canWrite: bool
    grantedAt: uint256


# Lưu trữ dữ liệu
patients: HashMap[address, bool]
doctors: HashMap[address, DoctorInfo]

# Hồ sơ theo từng bệnh nhân
records: HashMap[address, DynArray[HealthRecord, MAX_RECORDS]]

# bệnh nhân => (bác sĩ => quyền truy cập)
permissions: HashMap[address, HashMap[address, AccessPermission]]


# Sự kiện (Events)
event PatientRegistered:
    patient: indexed(address)

event DoctorRegistered:
    doctor: indexed(address)
    name: String[MAX_NAME_LEN]
    specialty: String[MAX_SPEC_LEN]

event AccessGranted:
    patient: indexed(address)
    doctor: indexed(address)
    canRead: bool
    canWrite: bool

event AccessRevoked:
    patient: indexed(address)
    doctor: indexed(address)

event RecordAdded:
    patient: indexed(address)
    by: indexed(address)
    index: uint256

event RecordViewed:
    viewer: indexed(address)
    patient: indexed(address)
    count: uint256


@internal
@view
def _is_patient(a: address) -> bool:
    return self.patients[a]


@internal
@view
def _is_doctor(a: address) -> bool:
    return self.doctors[a].registered


@internal
@view
def _has_read_access(patient: address, doctor: address) -> bool:
    if patient == doctor:
        # Cùng địa chỉ (bệnh nhân xem dữ liệu của chính mình)
        return self._is_patient(patient)
    perm: AccessPermission = self.permissions[patient][doctor]
    return perm.canRead


@internal
@view
def _has_write_access(patient: address, doctor: address) -> bool:
    if patient == doctor:
        # Bệnh nhân luôn có quyền ghi vào hồ sơ của mình
        return self._is_patient(patient)
    perm: AccessPermission = self.permissions[patient][doctor]
    return perm.canWrite


@external
def registerPatient():
    """Đăng ký người gọi làm bệnh nhân."""
    assert not self.patients[msg.sender], "Da la benh nhan"
    self.patients[msg.sender] = True
    log PatientRegistered(msg.sender)


@external
def registerDoctor(name: String[MAX_NAME_LEN], specialty: String[MAX_SPEC_LEN]):
    """Đăng ký người gọi làm bác sĩ."""
    assert not self.doctors[msg.sender].registered, "Da la bac si"
    self.doctors[msg.sender] = DoctorInfo({name: name, specialty: specialty, registered: True})
    log DoctorRegistered(msg.sender, name, specialty)


@external
def grantAccess(doctor: address):
    """Cấp quyền đọc/ghi cho bác sĩ. Người gọi phải là bệnh nhân."""
    assert self._is_patient(msg.sender), "Chi benh nhan"
    assert self._is_doctor(doctor), "Khong phai bac si"
    self.permissions[msg.sender][doctor] = AccessPermission({canRead: True, canWrite: True, grantedAt: block.timestamp})
    log AccessGranted(msg.sender, doctor, True, True)


@external
def revokeAccess(doctor: address):
    """Thu hồi quyền truy cập của bác sĩ. Người gọi phải là bệnh nhân."""
    assert self._is_patient(msg.sender), "Chi benh nhan"
    # Xóa quyền
    self.permissions[msg.sender][doctor] = AccessPermission({canRead: False, canWrite: False, grantedAt: 0})
    log AccessRevoked(msg.sender, doctor)


@external
def addHealthRecord(diagnosis: String[MAX_DIAGNOSIS_LEN], prescription: String[MAX_PRESCRIPTION_LEN], note: String[MAX_NOTE_LEN]):
    """
    Thêm hồ sơ cho người gọi (bệnh nhân). Bác sĩ nên dùng addHealthRecordFor.
    """
    assert self._is_patient(msg.sender), "Chi benh nhan"
    recs: DynArray[HealthRecord, MAX_RECORDS] = self.records[msg.sender]
    assert len(recs) < MAX_RECORDS, "Da dat gioi han ho so"

    new_rec: HealthRecord = HealthRecord({
        diagnosis: diagnosis,
        prescription: prescription,
        note: note,
        timestamp: block.timestamp,
        doctor: msg.sender
    })
    recs.append(new_rec)
    self.records[msg.sender] = recs
    log RecordAdded(msg.sender, msg.sender, len(recs) - 1)


@external
def addHealthRecordFor(patient: address, diagnosis: String[MAX_DIAGNOSIS_LEN], prescription: String[MAX_PRESCRIPTION_LEN], note: String[MAX_NOTE_LEN]):
    """Bác sĩ thêm hồ sơ cho bệnh nhân nếu có quyền ghi."""
    assert self._is_doctor(msg.sender), "Chi bac si"
    assert self._has_write_access(patient, msg.sender), "Khong co quyen ghi"
    recs: DynArray[HealthRecord, MAX_RECORDS] = self.records[patient]
    assert len(recs) < MAX_RECORDS, "Da dat gioi han ho so"

    new_rec: HealthRecord = HealthRecord({
        diagnosis: diagnosis,
        prescription: prescription,
        note: note,
        timestamp: block.timestamp,
        doctor: msg.sender
    })
    recs.append(new_rec)
    self.records[patient] = recs
    log RecordAdded(patient, msg.sender, len(recs) - 1)


@external
@view
def getRecordCount(patient: address) -> uint256:
    return len(self.records[patient])


@external
@view
def getRecord(patient: address, index: uint256) -> (String[MAX_DIAGNOSIS_LEN], String[MAX_PRESCRIPTION_LEN], String[MAX_NOTE_LEN], uint256, address):
    rec: HealthRecord = self.records[patient][index]
    return (rec.diagnosis, rec.prescription, rec.note, rec.timestamp, rec.doctor)


@external
@view
def viewHealthRecord(patient: address) -> DynArray[HealthRecord, MAX_RECORDS]:
    """Trả về hồ sơ nếu người xem có quyền đọc."""
    assert self._has_read_access(patient, msg.sender), "Khong co quyen doc"
    recs: DynArray[HealthRecord, MAX_RECORDS] = self.records[patient]
    # Event không được phát ra trong hàm view
    return recs
