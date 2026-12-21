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
> **Lưu ý kết nối:** App mặc định gọi `http://10.0.2.2:8000/api/v1` (trỏ thẳng vào backend đang chạy trên máy tính từ Android Emulator). Nếu chạy trên điện thoại thật cùng Wi-Fi, bấm biểu tượng **⚙ Cài đặt** góc phải trên màn hình app rồi đổi thành `http://<IP_LAN_MAY_TINH>:8000/api/v1`.

---

## 📦 Hướng dẫn Nộp bài đầy đủ 4 mục (theo đề bài mục VI)

### Mục 1: File Word đề thi TOEIC đã định dạng Tags
- Nộp file: `docs/2386400042_TOEIC_Test03.docx` (đầy đủ 100 câu 101–200 với các thẻ `[2386400042_...]`).

### Mục 2: File Word báo cáo giữa kỳ
- Nộp file: `docs/2386400042_BaoCao_GiuaKy.docx` (có thể mở Word kiểm tra lại thông tin lớp/tên giảng viên nếu cần bổ sung trên trang bìa).

### Mục 3: Upload Source Code lên GitHub & Quay video full screen demo lên Google Drive

#### Bước 3a — Đẩy toàn bộ dự án lên GitHub
Tạo 1 repository mới trên GitHub (đặt tên `2386400042_GiuaKy`, chế độ **Public**), sau đó chạy:
```powershell
cd e:\Anh\2386400042_GiuaKy
git init
"backend/.venv/`nbackend/*.db`nbackend/__pycache__/`nfrontend/.dart_tool/`nfrontend/build/" | Out-File -Encoding utf8 .gitignore
git add .
git commit -m "TOEIC Reading Midterm Project - 2386400042"
git branch -M main
git remote add origin https://github.com/<USERNAME_CUA_BAN>/2386400042_GiuaKy.git
git push -u origin main
```

#### Bước 3b — Kịch bản quay Video Full Screen Demo (khoảng 5–6 phút)
Dùng **OBS Studio** hoặc **Windows Game Bar (`Win + G`)** quay toàn màn hình lần lượt theo đúng 8 tiêu chí chấm điểm:
1. **(0:00–0:45)** Mở file `docs/2386400042_TOEIC_Test03.docx`, lướt cho thấy các thẻ `[2386400042_...]`, Part 5/6/7, đáp án đúng, gợi ý, hoán vị.
2. **(0:45–1:15)** Mở SSMS (hoặc file `database/schema_sqlserver.sql`), giới thiệu 7 bảng và view `vw_TopMissedQuestions`.
3. **(1:15–2:15)** Mở Website Giảng viên (`http://localhost:8000`):
   - Demo **upload file `.docx` bị lỗi** → hệ thống báo đỏ chi tiết lỗi và **rollback không lưu**.
   - Demo **upload file chuẩn `2386400042_TOEIC_Test03.docx`** → lưu thành công 100 câu.
4. **(2:15–2:50)** Vào **Xem trước & Chỉnh sửa**: lọc Part 5 / 6 / 7, sửa thử 1 câu hỏi hoặc gợi ý và nhấn Lưu; quay lại danh sách nhấn **Xuất bản**.
5. **(2:50–4:30)** Mở **Mobile App Flutter trên Android Emulator** (đặt cạnh link Figma):
   - Danh sách đề thi chỉ hiện đề đã xuất bản (tên, 75 phút, 100 câu).
   - Bắt đầu thi → xem Part 5, Part 6/7 (có bài đọc ở trên).
   - Chọn đáp án, **chạm lại để hủy chọn**, mở bảng 100 câu, nhấn **Nộp bài** hiện cảnh báo số câu chưa hoàn thành → xác nhận nộp.
6. **(4:30–5:10)** Xem **Kết quả bài thi** (điểm, đúng/sai/bỏ qua, lọc câu sai xem gợi ý `[2386400042_HINT]`).
7. **(5:10–5:45)** Quay lại Website Giảng viên → tab **Thống kê & Top 10 sai** cho thấy lượt làm bài, điểm TB và biểu đồ câu sai vừa phát sinh.
8. Upload video lên **Google Drive** → Chuột phải chọn **Chia sẻ (Share)** → **Bất kỳ ai có đường liên kết (Anyone with the link)** → **Người xem (Viewer)** → copy link nộp!

### Mục 4: Link giao diện Figma (2 link riêng)
- **Website Giảng viên:** https://www.figma.com/design/VTuEIyFP8nHgjg2YBnlS6c/2386400042---TOEIC-Lecturer-Web-Portal?node-id=0-1&t=0IRVjjS3FXgPeNnF-1
- **Mobile App Sinh viên:** https://www.figma.com/design/v5ZBnmEpJJsK9KVMfK6IgW/2386400042---TOEIC-Student-Mobile-App?node-id=0-1&t=hm8FTTkFJQHpyaTD-1
> ⚠️ **Quan trọng:** Nhớ mở cả 2 file Figma, nhấn **Share** → chọn **Anyone with the link can view** để giảng viên mở được không bị khóa quyền!
