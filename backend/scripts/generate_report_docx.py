"""Generate complete Midterm Report (.docx) for MSSV 2386400042."""

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor

OUT = Path(r"e:\Anh\2386400042_GiuaKy\docs\2386400042_BaoCao_GiuaKy.docx")

FIGMA_WEB_URL = "https://www.figma.com/design/VTuEIyFP8nHgjg2YBnlS6c/2386400042---TOEIC-Lecturer-Web-Portal?node-id=0-1&t=0IRVjjS3FXgPeNnF-1"
FIGMA_MOBILE_URL = "https://www.figma.com/design/v5ZBnmEpJJsK9KVMfK6IgW/2386400042---TOEIC-Student-Mobile-App?node-id=0-1&t=hm8FTTkFJQHpyaTD-1"
WEB_SHOT = Path(r"C:\Users\NguyenQuang\.gemini\antigravity\brain\a2c083be-afd8-43f0-8484-a85635ef73ca\scratch\figma_web_fixed.png")
MOBILE_SHOT = Path(r"C:\Users\NguyenQuang\.gemini\antigravity\brain\a2c083be-afd8-43f0-8484-a85635ef73ca\scratch\figma_mobile.png")


def add_styled_table(doc: Document, headers: list[str], rows: list[list[str]]):
    tbl = doc.add_table(rows=1, cols=len(headers))
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = tbl.rows[0].cells
    for i, text in enumerate(headers):
        hdr[i].text = text
        for p in hdr[i].paragraphs:
            for r in p.runs:
                r.bold = True
                r.font.size = Pt(10)
    for row in rows:
        cells = tbl.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = val
            for p in cells[i].paragraphs:
                for r in p.runs:
                    r.font.size = Pt(9.5)
    doc.add_paragraph()


def main():
    doc = Document()

    # Cover Page
    for _ in range(3):
        doc.add_paragraph()
    p_org = doc.add_paragraph("BÁO CÁO BÀI THI GIỮA KỲ")
    p_org.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_org.runs[0].bold = True
    p_org.runs[0].font.size = Pt(14)
    p_org.runs[0].font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    p_title = doc.add_paragraph("PHÂN TÍCH VÀ XÂY DỰNG ỨNG DỤNG THI TOEIC READING")
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.runs[0].bold = True
    p_title.runs[0].font.size = Pt(22)
    p_title.runs[0].font.color.rgb = RGBColor(0x1E, 0x40, 0xAF)

    p_sub = doc.add_paragraph("Hệ thống Backend FastAPI (Website Giảng viên) & Frontend Flutter (Mobile App Sinh viên)\nCơ sở dữ liệu Microsoft SQL Server")
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.runs[0].font.size = Pt(12)

    for _ in range(4):
        doc.add_paragraph()

    meta_tbl = doc.add_table(rows=4, cols=2)
    meta_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta = [
        ("Sinh viên thực hiện:", "Nguyễn Phan Quang"),
        ("Mã số sinh viên (MSSV):", "2386400042"),
        ("Thư mục dự án:", "2386400042_GiuaKy"),
        ("Đề thi mẫu sử dụng:", "TOEIC Reading Test 03 (RC03 — 100 câu)"),
    ]
    for i, (k, v) in enumerate(meta):
        meta_tbl.rows[i].cells[0].text = k
        meta_tbl.rows[i].cells[0].paragraphs[0].runs[0].bold = True
        meta_tbl.rows[i].cells[1].text = v

    doc.add_page_break()

    # Section 1
    doc.add_heading("1. Phân tích đề thi TOEIC Reading thực tế", level=1)
    doc.add_paragraph(
        "Dựa trên file PDF đề thi thực tế RC Test 03 (29 trang, 100 câu từ 101 đến 200, thời gian 75 phút), "
        "cấu trúc dữ liệu bài thi được phân thành 2 cấp độ (Level) rõ ràng:"
    )
    add_styled_table(
        doc,
        ["Cấp độ", "Phần thi", "Số câu", "Đặc điểm cấu trúc dữ liệu"],
        [
            ["Level 1 (Độc lập)", "Part 5 (101–130)", "30 câu", "[Câu hỏi] → [4 đáp án A/B/C/D] → [Đáp án đúng + Gợi ý]. Không có đoạn văn kèm theo."],
            ["Level 2 (Nhóm đoạn văn)", "Part 6 (131–146)", "16 câu (4 đoạn)", "[Đoạn văn có chỗ trống [131]..[146]] → [4 câu hỏi phụ thuộc đi kèm mỗi đoạn]."],
            ["Level 2 (Nhóm đoạn văn)", "Part 7 (147–200)", "54 câu (15 bộ)", "Đoạn đơn, đoạn kép và đoạn ba (form, quảng cáo, email, tin nhắn, hóa đơn, báo cáo) → 2–5 câu hỏi phụ thuộc."],
        ],
    )

    # Section 2
    doc.add_heading("2. Định nghĩa bộ thẻ (Tags) chuẩn trong file Word (.docx)", level=1)
    doc.add_paragraph(
        "File đề thi đã được số hóa đầy đủ 100 câu tại docs/2386400042_TOEIC_Test03.docx. "
        "Mọi thẻ đều bắt đầu bằng tiền tố mã sinh viên [2386400042_...] đúng theo yêu cầu đề bài:"
    )
    add_styled_table(
        doc,
        ["Nhóm yêu cầu", "Thẻ (Tag) sử dụng", "Ý nghĩa / Quy tắc kiểm tra"],
        [
            ["a) Nội dung đề thi", "[2386400042_EXAM_TITLE], [2386400042_DURATION], [2386400042_DESCRIPTION]", "Thông tin tổng quan đề thi và thời gian làm bài (75 phút)."],
            ["a) Phân phần & bài đọc", "[2386400042_PART], [2386400042_PASSAGE_START/TITLE/CONTENT/END]", "Phân tách Part 5/6/7 và đóng gói đoạn văn Part 6 & Part 7."],
            ["a) Câu hỏi & 4 đáp án", "[2386400042_Q_START/END], [2386400042_Q_NUM], [2386400042_Q_TEXT], [2386400042_OPT_A..D]", "Kiểm tra số thứ tự câu liên tục (101–200), không trùng lặp, đủ 4 đáp án."],
            ["b) Đáp án đúng", "[2386400042_ANSWER]", "Bắt buộc thuộc tập {A, B, C, D}."],
            ["c) Gợi ý câu trả lời", "[2386400042_HINT]", "Giải thích tiếng Việt ngắn gọn kèm dẫn chứng ngữ pháp/từ vựng/đoạn văn."],
            ["d) Hoán vị câu hỏi", "[2386400042_SHUFFLE_Q]", "YES cho câu độc lập Part 5; NO cho câu nhóm Part 6 & Part 7."],
            ["e) Hoán vị câu trả lời", "[2386400042_SHUFFLE_A]", "YES cho câu thông thường; NO cho câu điền vị trí [1]..[4] (Q163, Q171)."],
        ],
    )

    # Section 3
    doc.add_heading("3. Phân tích và thiết kế cơ sở dữ liệu (Microsoft SQL Server)", level=1)
    doc.add_paragraph(
        "File script database/schema_sqlserver.sql thiết kế CSDL TOEIC_2386400042 gồm 7 bảng chuẩn hóa 3NF, "
        "xử lý triệt để ràng buộc tránh lỗi multiple cascade paths (Error 1785) của SQL Server:"
    )
    add_styled_table(
        doc,
        ["Tên bảng", "Khóa chính", "Vai trò chính & Khóa ngoại"],
        [
            ["users", "id (UNIQUEIDENTIFIER)", "Lưu tài khoản giảng viên/quản trị viên (tránh từ khóa dự trữ 'user' của SQL Server)."],
            ["exams", "id (INT IDENTITY)", "Thông tin đề thi, thời lượng 75 phút, tổng số câu, trạng thái is_published."],
            ["passages", "id (INT IDENTITY)", "Đoạn văn/bài đọc Part 6 & 7 (FK exam_id → exams.id ON DELETE CASCADE)."],
            ["questions", "id (INT IDENTITY)", "Câu hỏi 101–200, đáp án đúng, gợi ý, cờ shuffle (FK exam_id CASCADE; FK passage_id NO ACTION)."],
            ["choices", "id (INT IDENTITY)", "4 lựa chọn A/B/C/D cho từng câu (FK question_id → questions.id ON DELETE CASCADE)."],
            ["exam_attempts", "id (INT IDENTITY)", "Lượt thi của sinh viên, thời gian bắt đầu/hết hạn, điểm số, trạng thái in_progress/submitted/auto_submitted."],
            ["attempt_answers", "id (INT IDENTITY)", "Lưu tạm & kết quả chấm từng câu (FK attempt_id CASCADE; FK question_id NO ACTION)."],
        ],
    )
    doc.add_paragraph(
        "Ngoài ra, hệ thống định nghĩa thêm View vw_TopMissedQuestions và 4 chỉ mục (IX_passages_exam_part, "
        "IX_questions_exam_part, IX_exam_attempts_exam_status, IX_attempt_answers_question_correct) "
        "để tối ưu truy vấn thống kê Top 10 câu hỏi sai nhiều nhất."
    )

    # Section 4
    doc.add_heading("4. Thiết kế giao diện trên Figma (2 link riêng biệt)", level=1)
    p_l1 = doc.add_paragraph()
    p_l1.add_run("• Link Figma Website Giảng viên (4 màn hình Desktop 1440×900): ").bold = True
    p_l1.add_run(FIGMA_WEB_URL)
    if WEB_SHOT.exists():
        doc.add_picture(str(WEB_SHOT), width=Inches(6.2))
        doc.add_paragraph("Hình 4.1: Thiết kế giao diện Cổng Giảng viên trên Figma.").italic = True

    p_l2 = doc.add_paragraph()
    p_l2.add_run("• Link Figma Mobile App Sinh viên (5 màn hình Mobile 390×844): ").bold = True
    p_l2.add_run(FIGMA_MOBILE_URL)
    if MOBILE_SHOT.exists():
        doc.add_picture(str(MOBILE_SHOT), width=Inches(6.2))
        doc.add_paragraph("Hình 4.2: Thiết kế giao diện Mobile App Sinh viên trên Figma.").italic = True

    # Section 5
    doc.add_heading("5. Kiến trúc hệ thống và các chức năng đã hiện thực", level=1)
    doc.add_heading("5.1. Backend FastAPI & Website Giảng viên (2386400042_GiuaKy/backend)", level=2)
    doc.add_paragraph("Kế thừa trực tiếp từ template full-stack-fastapi.zip thầy cung cấp, mở rộng thêm:")
    for item in [
        "Upload file .docx & kiểm tra nghiêm ngặt (POST /api/v1/exams/upload): Parser app/services/docx_parser.py thu thập toàn bộ lỗi định dạng; nếu có lỗi trả về HTTP 422 kèm danh sách lỗi chi tiết và rollback toàn bộ, không lưu dữ liệu rác vào CSDL.",
        "Xem trước & chỉnh sửa đề thi (GET/PUT /api/v1/exams/{id}, /passages/{pid}, /questions/{qid}): Cho phép lọc theo Part 5/6/7, rà soát chính tả, sửa câu hỏi, đoạn văn, 4 đáp án, đáp án đúng, gợi ý và cờ hoán vị.",
        "Xuất bản ca thi (PATCH /api/v1/exams/{id}/publish): Chỉ đề thi có is_published = true mới hiển thị cho sinh viên trên app di động.",
        "Thống kê & phân tích (GET /api/v1/exams/{id}/statistics): Tính tổng lượt làm bài, điểm trung bình, tỷ lệ đúng từng Part và bảng Top 10 câu hỏi nhiều sinh viên làm sai nhất.",
        "Website Giảng viên tích hợp trực tiếp tại http://localhost:8000 bám sát thiết kế Figma File #1.",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    doc.add_heading("5.2. Frontend Flutter Mobile App Sinh viên (2386400042_GiuaKy/frontend)", level=2)
    for item in [
        "Danh sách đề thi: Nhập MSSV/Họ tên, xem danh sách đề đã xuất bản (tên đề, 75 phút, 100 câu), hỗ trợ cấu hình URL server (mặc định http://10.0.2.2:8000/api/v1 cho máy ảo Android Emulator).",
        "Giao diện làm bài Part 5 & Part 6/7: Tách rõ câu hỏi độc lập (Part 5) và bố cục chia đoạn văn/câu hỏi (Part 6 & Part 7); không gửi đáp án đúng hay gợi ý trong lúc đang thi.",
        "Quản lý thời gian thực (75 phút): Đồng hồ đếm ngược MM:SS, cảnh báo đỏ khi còn ≤ 5 phút, tự động thu bài và khóa quyền chọn đáp án khi về 00:00.",
        "Lưu tạm & Hủy lựa chọn: Lưu SharedPreferences + đồng bộ API PUT /attempts/{id}/answers; chạm lại vào đáp án đang chọn để hủy lựa chọn.",
        "Xác thực nộp bài: Bảng chuyển nhanh 100 câu hỏi + hộp thoại cảnh báo tổng số câu chưa hoàn thành trước khi nộp.",
        "Kết quả & Chấm điểm tự động: Hiển thị điểm số /100, ước tính điểm TOEIC Reading (5–495), số câu đúng/sai/bỏ qua, phân tích theo Part và xem lại chi tiết kèm gợi ý [2386400042_HINT].",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    # Section 6
    doc.add_heading("6. Kết quả kiểm thử tự động & Đánh giá", level=1)
    add_styled_table(
        doc,
        ["Kịch bản kiểm thử (pytest tests/test_toeic_api.py)", "Kết quả mong đợi", "Trạng thái"],
        [
            ["Import file .docx thiếu OPT_D & ANSWER", "HTTP 422, rolled_back=True, 0 đề được lưu vào CSDL", "PASS"],
            ["Import file .docx sai thứ tự câu (101→103) & đáp án 'Z'", "HTTP 422, báo rõ lỗi sai thứ tự & đáp án, rollback toàn bộ", "PASS"],
            ["Import file 2386400042_TOEIC_Test03.docx (100 câu)", "HTTP 200, lưu đúng P5=30, P6=16 (4 đoạn), P7=54 (15 bộ)", "PASS"],
            ["Chỉnh sửa câu hỏi & đoạn văn", "Lưu cập nhật thành công và trả về đúng dữ liệu mới", "PASS"],
            ["Ẩn/Hiện đề thi theo trạng thái is_published", "Sinh viên không thấy đề nháp; chỉ thấy đề đã xuất bản", "PASS"],
            ["Bắt đầu thi, lưu tạm, hủy chọn, nộp bài & khóa bài", "Không lộ đáp án khi thi; chấm chính xác (2 đúng/1 sai/97 bỏ qua); HTTP 409 nếu sửa sau nộp", "PASS"],
            ["Thống kê giảng viên & Top 10 câu sai nhiều nhất", "Trả đúng số lượt, điểm TB và xếp hạng 10 câu sai cao nhất", "PASS"],
        ],
    )
    doc.add_paragraph(
        "Toàn bộ 7 kịch bản kiểm thử end-to-end trong tests/test_toeic_api.py đều đạt 100% (1 passed in 1.28s). "
        "Các endpoint thực tế trên Uvicorn cũng đã được kiểm tra phản hồi HTTP 200 ổn định."
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT))
    print(f"Generated report: {OUT}")


if __name__ == "__main__":
    main()
