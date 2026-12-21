# Dự án giữa kỳ: Ứng dụng Thi TOEIC Reading (`2386400042_GiuaKy`)

- **Sinh viên thực hiện:** Nguyễn Phan Quang
- **MSSV:** `2386400042`
- **Đề thi mẫu:** TOEIC Reading Test 03 (`RC03` — 100 câu: Part 5, Part 6, Part 7)
- **Backend & Website Giảng viên:** FastAPI (từ `full-stack-fastapi-template`) + Microsoft SQL Server
- **Frontend Mobile App Sinh viên:** Flutter (Android Emulator)

---

## 🔗 Link Thiết kế Figma (2 link riêng biệt)

1. **Website Giảng viên (Desktop 1440×900 — 4 màn hình):**
   https://www.figma.com/design/VTuEIyFP8nHgjg2YBnlS6c/2386400042---TOEIC-Lecturer-Web-Portal?node-id=0-1&t=0IRVjjS3FXgPeNnF-1
2. **Mobile App Sinh viên (Mobile 390×844 — 5 màn hình):**
   https://www.figma.com/design/v5ZBnmEpJJsK9KVMfK6IgW/2386400042---TOEIC-Student-Mobile-App?node-id=0-1&t=hm8FTTkFJQHpyaTD-1

---

## 📁 Cấu trúc thư mục

```text
2386400042_GiuaKy/
├── backend/                     # FastAPI API + Website Giảng viên + Parser .docx
│   ├── app/
│   │   ├── api/routes/exams.py  # Import .docx, xem trước, sửa, xuất bản, thống kê Top 10
│   │   ├── api/routes/student.py# DS đề mở, bắt đầu thi (shuffle), lưu tạm, nộp & chấm điểm
│   │   ├── services/docx_parser.py  # Kiểm tra nghiêm ngặt thẻ [2386400042_...] & rollback
│   │   ├── services/grading.py      # Hoán vị, chấm điểm tự động & thống kê Top 10 sai
│   │   ├── web/                     # Giao diện Website Giảng viên (HTML/CSS/JS)
│   │   └── models.py                # SQLModel ORM + DTO schemas
│   ├── scripts/
│   │   ├── generate_test03_docx.py  # Script tạo file Word 100 câu
│   │   ├── seed_test03.py           # Seed sẵn Test 03 vào CSDL
│   │   └── generate_report_docx.py  # Script tạo báo cáo Word
│   └── tests/test_toeic_api.py      # Bộ kiểm thử tự động pytest
├── frontend/                    # Ứng dụng di động Flutter cho sinh viên
│   └── lib/
│       ├── config/api_config.dart
│       ├── models/exam_models.dart
│       ├── services/api_service.dart
│       └── screens/
│           ├── exam_list_screen.dart
│           ├── exam_taking_screen.dart
│           └── exam_result_screen.dart
├── database/
│   └── schema_sqlserver.sql     # Script tạo CSDL Microsoft SQL Server (7 bảng + View + Index)
├── docs/
│   ├── 2386400042_TOEIC_Test03.docx # File Word đề thi 100 câu định dạng chuẩn tags
│   └── 2386400042_BaoCao_GiuaKy.docx# File Word báo cáo giữa kỳ
└── README.md
```

---

## ⚙️ Hướng dẫn cài đặt & chạy dự án

### 1. Thiết lập Cơ sở dữ liệu Microsoft SQL Server
1. Mở **SQL Server Management Studio (SSMS)**.
2. Mở file `database/schema_sqlserver.sql` và nhấn **Execute (F5)** để tạo CSDL `TOEIC_2386400042` cùng 7 bảng, indexes và view `vw_TopMissedQuestions`.
3. Mở file `backend/.env` và chuyển sang dòng kết nối SQL Server:
   ```env
   DATABASE_URL=mssql+pyodbc://sa:MatKhauCuaBan@localhost:1433/TOEIC_2386400042?driver=ODBC+Driver+17+for+SQL+Server&TrustServerCertificate=yes
   ```
   *(Mặc định `.env` đang để SQLite để bạn chạy thử ngay mà không cần cài SQL Server trước.)*

### 2. Chạy Backend FastAPI & Website Giảng viên
```powershell
cd e:\Anh\2386400042_GiuaKy\backend
.\.venv\Scripts\python.exe scripts\seed_test03.py
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
- **Website Giảng viên:** http://localhost:8000
- **Swagger API Docs:** http://localhost:8000/docs

### 3. Chạy Kiểm thử tự động (pytest)
```powershell
cd e:\Anh\2386400042_GiuaKy\backend
.\.venv\Scripts\python.exe -m pytest tests\test_toeic_api.py -v --noconftest
```

### 4. Chạy Mobile App Sinh viên (Flutter trên Android Emulator)
1. Cài đặt **Flutter SDK** và **Android Studio** (mở sẵn máy ảo Android Emulator).
2. Chạy lệnh:
```powershell
cd e:\Anh\2386400042_GiuaKy\frontend
flutter pub get
flutter run
```

