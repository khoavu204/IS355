from ape import accounts, project


def main(contract_address: str | None = None):
    # Tải các tài khoản đã tạo trước đó
    deployer = accounts.load("deployer")
    patient_a = accounts.load("patient_a")
    patient_b = accounts.load("patient_b")
    doctor_x = accounts.load("doctor_x")

    # Lấy instance hợp đồng (triển khai nếu chưa có)
    if contract_address:
        dhr = project.DHR.at(contract_address)
    else:
        dhr = deployer.deploy(project.DHR)
        contract_address = dhr.address

    print(f"Sử dụng DHR tại địa chỉ: {contract_address}")

    # 1) Đăng ký người dùng
    print("Đang đăng ký Bệnh nhân A...")
    dhr.registerPatient(sender=patient_a)
    print("Đang đăng ký Bệnh nhân B...")
    dhr.registerPatient(sender=patient_b)
    print("Đang đăng ký Bác sĩ X...")
    dhr.registerDoctor("Dr. X", "Đa khoa", sender=doctor_x)

    # 2) Cấp quyền A -> Bác sĩ X
    print("Bệnh nhân A cấp quyền cho Bác sĩ X...")
    dhr.grantAccess(doctor_x.address, sender=patient_a)

    # 3) Bác sĩ thêm hồ sơ mới cho Bệnh nhân A
    print("Bác sĩ X thêm hồ sơ cho Bệnh nhân A...")
    dhr.addHealthRecordFor(
        patient_a.address,
        "Cảm cúm",
        "Paracetamol 500mg",
        "Nghỉ ngơi 3 ngày",
        sender=doctor_x,
    )

    # 4) Bệnh nhân A xem hồ sơ của mình
    cnt = dhr.getRecordCount(patient_a.address)
    print(f"Số hồ sơ của Bệnh nhân A: {cnt}")
    for i in range(cnt):
        r = dhr.getRecord(patient_a.address, i)
        print(f"Hồ sơ {i}: {r}")

    # 5) Thu hồi quyền
    print("Thu hồi quyền của Bác sĩ X từ Bệnh nhân A...")
    dhr.revokeAccess(doctor_x.address, sender=patient_a)

    print("Kịch bản hoàn tất.")
