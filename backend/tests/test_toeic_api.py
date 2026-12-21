"""End-to-end tests for TOEIC Reading Midterm Backend (MSSV: 2386400042)."""

from __future__ import annotations

import io
from pathlib import Path

import pytest
from docx import Document
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine, select
from sqlmodel.pool import StaticPool

from app.api.deps import get_db
from app.main import app
from app.models import Exam

TEST03_DOCX = Path(r"e:\Anh\2386400042_GiuaKy\docs\2386400042_TOEIC_Test03.docx")


def _make_docx_bytes(lines: list[str]) -> bytes:
    doc = Document()
    for line in lines:
        doc.add_paragraph(line)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


@pytest.fixture()
def test_session_and_client():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(test_engine)

    def override_get_db():
        with Session(test_engine) as s:
            yield s

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield test_engine, client
    app.dependency_overrides.clear()


def test_full_toeic_workflow_and_rollback(test_session_and_client):
    test_engine, client = test_session_and_client

    # 1. Lecturer portal HTML loads
    r_home = client.get("/")
    assert r_home.status_code == 200
    assert "2386400042" in r_home.text

    # 2. Invalid DOCX #1: missing ANSWER & missing OPT_D & wrong prefix -> HTTP 422 + rollback
    bad_bytes = _make_docx_bytes([
        "[2386400042_EXAM_TITLE] Đề lỗi",
        "[2386400042_DURATION] 75",
        "[2386400042_PART] 5",
        "[2386400042_Q_START]",
        "[2386400042_Q_NUM] 101",
        "[2386400042_Q_TEXT] Test question",
        "[2386400042_OPT_A] a",
        "[2386400042_OPT_B] b",
        "[2386400042_OPT_C] c",
        "[2386400042_HINT] Some hint",
        "[2386400042_SHUFFLE_Q] YES",
        "[2386400042_SHUFFLE_A] YES",
        "[2386400042_Q_END]",
    ])
    r_bad = client.post(
        "/api/v1/exams/upload",
        files={"file": ("bad.docx", bad_bytes, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    )
    assert r_bad.status_code == 422
    bad_data = r_bad.json()
    assert bad_data["rolled_back"] is True
    assert any("OPT_D" in e for e in bad_data["errors"])
    assert any("ANSWER" in e for e in bad_data["errors"])

    # Verify DB has 0 exams (atomic rollback!)
    with Session(test_engine) as s:
        assert len(list(s.exec(select(Exam)).all())) == 0

    # 3. Invalid DOCX #2: non-sequential question numbers (101 then 103) -> HTTP 422 + rollback
    seq_bad = _make_docx_bytes([
        "[2386400042_EXAM_TITLE] Đề sai thứ tự",
        "[2386400042_DURATION] 75",
        "[2386400042_PART] 5",
        "[2386400042_Q_START]",
        "[2386400042_Q_NUM] 101",
        "[2386400042_Q_TEXT] Q1",
        "[2386400042_OPT_A] a", "[2386400042_OPT_B] b", "[2386400042_OPT_C] c", "[2386400042_OPT_D] d",
        "[2386400042_ANSWER] A", "[2386400042_HINT] h1", "[2386400042_SHUFFLE_Q] YES", "[2386400042_SHUFFLE_A] YES",
        "[2386400042_Q_END]",
        "[2386400042_Q_START]",
        "[2386400042_Q_NUM] 103",
        "[2386400042_Q_TEXT] Q2",
        "[2386400042_OPT_A] a", "[2386400042_OPT_B] b", "[2386400042_OPT_C] c", "[2386400042_OPT_D] d",
        "[2386400042_ANSWER] Z", "[2386400042_HINT] h2", "[2386400042_SHUFFLE_Q] YES", "[2386400042_SHUFFLE_A] YES",
        "[2386400042_Q_END]",
    ])
    r_seq = client.post(
        "/api/v1/exams/upload",
        files={"file": ("seq_bad.docx", seq_bad, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    )
    assert r_seq.status_code == 422
    assert any("Sai số thứ tự" in e for e in r_seq.json()["errors"])
    assert any("ANSWER" in e for e in r_seq.json()["errors"])
    with Session(test_engine) as s:
        assert len(list(s.exec(select(Exam)).all())) == 0

    # 4. Upload the REAL 100-question TOEIC Test 03 .docx
    real_bytes = TEST03_DOCX.read_bytes()
    r_ok = client.post(
        "/api/v1/exams/upload",
        files={"file": (TEST03_DOCX.name, real_bytes, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    )
    assert r_ok.status_code == 200, r_ok.text
    exam_summary = r_ok.json()["exam"]
    exam_id = exam_summary["id"]
    assert exam_summary["total_questions"] == 100
    assert exam_summary["part5_count"] == 30
    assert exam_summary["part6_count"] == 16
    assert exam_summary["part7_count"] == 54
    assert exam_summary["is_published"] is False

    # 5. Student MUST NOT see unpublished exam
    r_stu_empty = client.get("/api/v1/student/exams")
    assert r_stu_empty.status_code == 200
    assert len(r_stu_empty.json()) == 0

    # 6. Lecturer previews & edits a question + a passage
    r_det = client.get(f"/api/v1/exams/{exam_id}")
    assert r_det.status_code == 200
    detail = r_det.json()
    assert len(detail["passages"]) == 19  # 4 Part 6 + 15 Part 7
    assert len(detail["questions"]) == 100

    q101 = detail["questions"][0]
    r_edit_q = client.put(
        f"/api/v1/exams/{exam_id}/questions/{q101['id']}",
        json={"hint": "Gợi ý đã được giảng viên chỉnh sửa."},
    )
    assert r_edit_q.status_code == 200
    assert r_edit_q.json()["hint"] == "Gợi ý đã được giảng viên chỉnh sửa."

    p0 = detail["passages"][0]
    r_edit_p = client.put(
        f"/api/v1/exams/{exam_id}/passages/{p0['id']}",
        json={"title": p0["title"] + " (Reviewed)"},
    )
    assert r_edit_p.status_code == 200
    assert "(Reviewed)" in r_edit_p.json()["title"]

    # 7. Lecturer publishes the exam
    r_pub = client.patch(f"/api/v1/exams/{exam_id}/publish", json={"is_published": True})
    assert r_pub.status_code == 200
    assert r_pub.json()["is_published"] is True

    r_stu_list = client.get("/api/v1/student/exams")
    assert r_stu_list.status_code == 200
    assert len(r_stu_list.json()) == 1
    assert r_stu_list.json()[0]["total_questions"] == 100

    # 8. Student starts exam -> verify NO correct_option or hint leaked
    r_start = client.post(
        f"/api/v1/student/exams/{exam_id}/start",
        json={"student_code": "2386400042", "student_name": "Nguyễn Phan Quang"},
    )
    assert r_start.status_code == 200
    session_data = r_start.json()
    attempt_id = session_data["attempt_id"]
    assert len(session_data["questions"]) == 100
    first_q = session_data["questions"][0]
    assert "correct_option" not in first_q
    assert "hint" not in first_q

    # Map correct answers for deterministic grading verification
    q_answer_key = {q["id"]: q["correct_option"] for q in detail["questions"]}
    all_q_ids = [q["id"] for q in detail["questions"]]

    # Save 3 answers temporarily, then DESELECT 1 of them (set null)
    r_draft = client.put(
        f"/api/v1/student/attempts/{attempt_id}/answers",
        json={
            "answers": [
                {"question_id": all_q_ids[0], "selected_option": q_answer_key[all_q_ids[0]]},  # correct
                {"question_id": all_q_ids[1], "selected_option": "D" if q_answer_key[all_q_ids[1]] != "D" else "A"},  # wrong
                {"question_id": all_q_ids[2], "selected_option": None},  # deselected -> skipped
            ]
        },
    )
    assert r_draft.status_code == 200

    # Submit: add 1 more correct (Q4) => total 2 correct, 1 wrong, 97 skipped
    r_sub = client.post(
        f"/api/v1/student/attempts/{attempt_id}/submit",
        json={
            "answers": {str(all_q_ids[3]): q_answer_key[all_q_ids[3]]},
            "auto_submitted": False,
        },
    )
    assert r_sub.status_code == 200
    res = r_sub.json()
    assert res["correct_count"] == 2
    assert res["wrong_count"] == 1
    assert res["skipped_count"] == 97
    assert res["score"] == 2.0
    assert res["status"] == "submitted"

    # Attempt MUST be locked after submission
    r_locked = client.put(
        f"/api/v1/student/attempts/{attempt_id}/answers",
        json={"answers": [{"question_id": all_q_ids[0], "selected_option": "A"}]},
    )
    assert r_locked.status_code == 409

    # 9. Lecturer statistics & Top 10 most missed questions
    r_stat = client.get(f"/api/v1/exams/{exam_id}/statistics")
    assert r_stat.status_code == 200
    stat = r_stat.json()
    assert stat["total_attempts"] == 1
    assert stat["avg_score"] == 2.0
    assert len(stat["top_missed_questions"]) == 10
    assert stat["top_missed_questions"][0]["missed_count"] == 1
