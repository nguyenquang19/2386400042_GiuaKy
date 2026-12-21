"""Student API endpoints: list published exams, start attempt, save drafts, submit & grade."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, HTTPException
from sqlmodel import select

from app.api.deps import SessionDep
from app.models import (
    AttemptAnswer,
    Choice,
    Exam,
    ExamAttempt,
    ExamResultDTO,
    Message,
    Passage,
    Question,
    SaveAnswersRequest,
    StartExamRequest,
    StartExamResponse,
    StudentExamDTO,
    SubmitExamRequest,
)
from app.services.grading import (
    OPTION_LABELS,
    build_result_dto,
    build_student_paper,
    grade_attempt,
    serialize_paper_meta,
)

router = APIRouter(prefix="/student", tags=["student"])


@router.get("/exams", response_model=list[StudentExamDTO])
def list_published_exams(session: SessionDep) -> list[StudentExamDTO]:
    """Return ONLY published exams visible to students."""
    exams = list(
        session.exec(
            select(Exam).where(Exam.is_published == True).order_by(Exam.id.desc())  # noqa: E712
        ).all()
    )
    return [
        StudentExamDTO(
            id=e.id,  # type: ignore[arg-type]
            title=e.title,
            description=e.description,
            duration_minutes=e.duration_minutes,
            total_questions=e.total_questions,
        )
        for e in exams
    ]


@router.post("/exams/{exam_id}/start", response_model=StartExamResponse)
def start_exam(
    exam_id: int, body: StartExamRequest, session: SessionDep
) -> StartExamResponse:
    exam = session.get(Exam, exam_id)
    if not exam:
        raise HTTPException(status_code=404, detail="Không tìm thấy đề thi.")
    if not exam.is_published:
        raise HTTPException(
            status_code=403,
            detail="Đề thi này chưa được giảng viên xuất bản.",
        )

    passages = list(
        session.exec(select(Passage).where(Passage.exam_id == exam_id)).all()
    )
    questions = list(
        session.exec(select(Question).where(Question.exam_id == exam_id)).all()
    )
    q_ids = [q.id for q in questions if q.id is not None]
    choices = list(session.exec(select(Choice).where(Choice.question_id.in_(q_ids))).all()) if q_ids else []
    choices_by_q: dict[int, list[Choice]] = {}
    for ch in choices:
        choices_by_q.setdefault(ch.question_id, []).append(ch)

    passage_dtos, student_questions, paper_meta = build_student_paper(
        passages, questions, choices_by_q
    )

    now = datetime.now(UTC)
    expires_at = now + timedelta(minutes=exam.duration_minutes)

    attempt = ExamAttempt(
        exam_id=exam_id,
        student_code=body.student_code.strip(),
        student_name=body.student_name.strip(),
        status="in_progress",
        started_at=now,
        expires_at=expires_at,
        paper_order_json=serialize_paper_meta(paper_meta),
    )
    session.add(attempt)
    session.commit()
    session.refresh(attempt)
    assert attempt.id is not None

    return StartExamResponse(
        attempt_id=attempt.id,
        exam_id=exam_id,
        exam_title=exam.title,
        student_code=attempt.student_code,
        student_name=attempt.student_name,
        duration_minutes=exam.duration_minutes,
        total_questions=len(student_questions),
        started_at=attempt.started_at,
        expires_at=attempt.expires_at,
        passages=passage_dtos,
        questions=student_questions,
        saved_answers={},
    )


@router.put("/attempts/{attempt_id}/answers", response_model=Message)
def save_draft_answers(
    attempt_id: int, body: SaveAnswersRequest, session: SessionDep
) -> Message:
    """Temporarily save, update, or clear (deselect) student answers before submission."""
    attempt = session.get(ExamAttempt, attempt_id)
    if not attempt:
        raise HTTPException(status_code=404, detail="Không tìm thấy lượt làm bài.")
    if attempt.status != "in_progress":
        raise HTTPException(
            status_code=409,
            detail="Bài thi đã nộp hoặc hết giờ, không thể chỉnh sửa đáp án.",
        )

    valid_q_ids = {
        q_id
        for q_id in session.exec(
            select(Question.id).where(Question.exam_id == attempt.exam_id)
        ).all()
        if q_id is not None
    }
    existing_rows = list(
        session.exec(select(AttemptAnswer).where(AttemptAnswer.attempt_id == attempt_id)).all()
    )
    existing_map = {r.question_id: r for r in existing_rows}

    now = datetime.now(UTC)
    saved_count = 0
    for item in body.answers:
        if item.question_id not in valid_q_ids:
            continue
        sel: str | None = None
        if item.selected_option is not None and item.selected_option.strip():
            cand = item.selected_option.strip().upper()
            if cand not in OPTION_LABELS:
                raise HTTPException(
                    status_code=422,
                    detail=f"Lựa chọn '{item.selected_option}' không hợp lệ (chỉ chấp nhận A, B, C, D hoặc null).",
                )
            sel = cand

        if item.question_id in existing_map:
            row = existing_map[item.question_id]
            row.selected_option = sel
            row.updated_at = now
            session.add(row)
        else:
            session.add(
                AttemptAnswer(
                    attempt_id=attempt_id,
                    question_id=item.question_id,
                    selected_option=sel,
                    is_correct=False,
                    updated_at=now,
                )
            )
        saved_count += 1

    session.commit()
    return Message(message=f"Đã lưu tạm {saved_count} câu trả lời.")


@router.post("/attempts/{attempt_id}/submit", response_model=ExamResultDTO)
def submit_exam(
    attempt_id: int, body: SubmitExamRequest, session: SessionDep
) -> ExamResultDTO:
    """Lock attempt, auto-grade answers against key, and return result + hints."""
    attempt = session.get(ExamAttempt, attempt_id)
    if not attempt:
        raise HTTPException(status_code=404, detail="Không tìm thấy lượt làm bài.")
    exam = session.get(Exam, attempt.exam_id)
    if not exam:
        raise HTTPException(status_code=404, detail="Không tìm thấy đề thi.")

    if attempt.status != "in_progress":
        raise HTTPException(
            status_code=409,
            detail="Bài thi này đã được nộp trước đó.",
        )

    return grade_attempt(
        session=session,
        attempt=attempt,
        exam=exam,
        incoming_answers=body.answers,
        auto_submitted=body.auto_submitted,
    )


@router.get("/attempts/{attempt_id}/result", response_model=ExamResultDTO)
def get_attempt_result(attempt_id: int, session: SessionDep) -> ExamResultDTO:
    attempt = session.get(ExamAttempt, attempt_id)
    if not attempt:
        raise HTTPException(status_code=404, detail="Không tìm thấy lượt làm bài.")
    if attempt.status == "in_progress":
        raise HTTPException(status_code=400, detail="Bài thi chưa được nộp.")
    exam = session.get(Exam, attempt.exam_id)
    if not exam:
        raise HTTPException(status_code=404, detail="Không tìm thấy đề thi.")
    return build_result_dto(session, attempt, exam)
