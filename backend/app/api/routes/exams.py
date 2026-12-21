"""Lecturer API endpoints: Word import (strict rollback), preview, edit, publish, analytics."""

from __future__ import annotations

from datetime import UTC, datetime

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import JSONResponse
from sqlmodel import select

from app.api.deps import SessionDep
from app.core.config import settings
from app.models import (
    AttemptAnswer,
    Choice,
    ChoiceDTO,
    Exam,
    ExamAttempt,
    ExamDetailDTO,
    ExamStatisticsDTO,
    ExamSummaryDTO,
    ExamUpdateRequest,
    Message,
    OverviewStatisticsDTO,
    Passage,
    PassageDTO,
    PassageUpdateRequest,
    PublishToggleRequest,
    Question,
    QuestionLecturerDTO,
    QuestionUpdateRequest,
)
from app.services.docx_parser import DocxValidationError, parse_toeic_docx
from app.services.grading import compute_exam_statistics

router = APIRouter(prefix="/exams", tags=["exams"])


def _build_exam_summary(session: SessionDep, exam: Exam) -> ExamSummaryDTO:
    assert exam.id is not None
    questions = list(session.exec(select(Question).where(Question.exam_id == exam.id)).all())
    attempts = list(
        session.exec(
            select(ExamAttempt).where(
                ExamAttempt.exam_id == exam.id,
                ExamAttempt.status.in_(["submitted", "auto_submitted"]),
            )
        ).all()
    )
    avg_score = round(sum(a.score for a in attempts) / len(attempts), 2) if attempts else 0.0
    return ExamSummaryDTO(
        id=exam.id,
        title=exam.title,
        description=exam.description,
        duration_minutes=exam.duration_minutes,
        total_questions=exam.total_questions,
        is_published=exam.is_published,
        source_filename=exam.source_filename,
        attempt_count=len(attempts),
        avg_score=avg_score,
        part5_count=sum(1 for q in questions if q.part == 5),
        part6_count=sum(1 for q in questions if q.part == 6),
        part7_count=sum(1 for q in questions if q.part == 7),
        created_at=exam.created_at,
        updated_at=exam.updated_at,
    )


@router.get("/statistics/overview", response_model=OverviewStatisticsDTO)
def get_overview_statistics(session: SessionDep) -> OverviewStatisticsDTO:
    exams = list(session.exec(select(Exam).order_by(Exam.id.desc())).all())
    summaries = [_build_exam_summary(session, e) for e in exams]
    submitted = list(
        session.exec(
            select(ExamAttempt).where(ExamAttempt.status.in_(["submitted", "auto_submitted"]))
        ).all()
    )
    overall_avg = round(sum(a.score for a in submitted) / len(submitted), 2) if submitted else 0.0
    return OverviewStatisticsDTO(
        total_exams=len(exams),
        published_exams=sum(1 for e in exams if e.is_published),
        total_attempts=len(submitted),
        overall_avg_score=overall_avg,
        exams=summaries,
    )


@router.get("/", response_model=list[ExamSummaryDTO])
def list_exams(session: SessionDep) -> list[ExamSummaryDTO]:
    exams = list(session.exec(select(Exam).order_by(Exam.id.desc())).all())
    return [_build_exam_summary(session, e) for e in exams]


@router.post("/upload")
async def upload_exam_docx(
    session: SessionDep,
    file: UploadFile = File(...),
):
    """Upload and strictly parse a formatted TOEIC .docx file.

    On ANY validation error, rolls back completely (saves NOTHING to DB)
    and returns HTTP 422 with the full list of errors for the lecturer to fix.
    """
    filename = file.filename or "exam.docx"
    if not filename.lower().endswith(".docx"):
        return JSONResponse(
            status_code=422,
            content={
                "message": "Chỉ chấp nhận file Microsoft Word định dạng .docx.",
                "errors": [f"File tải lên '{filename}' không có phần mở rộng .docx."],
                "rolled_back": True,
            },
        )

    file_bytes = await file.read()
    if not file_bytes:
        return JSONResponse(
            status_code=422,
            content={
                "message": "File tải lên bị rỗng.",
                "errors": ["File không có nội dung dữ liệu."],
                "rolled_back": True,
            },
        )

    try:
        parsed = parse_toeic_docx(file_bytes, expected_prefix=settings.TAG_PREFIX)
    except DocxValidationError as exc:
        return JSONResponse(
            status_code=422,
            content={
                "message": f"Import thất bại ({len(exc.errors)} lỗi định dạng). Đã hủy toàn bộ và KHÔNG lưu vào CSDL.",
                "errors": exc.errors,
                "rolled_back": True,
            },
        )

    # Atomic DB save inside a single transaction
    try:
        now = datetime.now(UTC)
        exam = Exam(
            title=parsed.title,
            description=parsed.description or None,
            duration_minutes=parsed.duration_minutes,
            total_questions=len(parsed.questions),
            is_published=False,
            source_filename=filename,
            tag_prefix=parsed.tag_prefix,
            created_at=now,
            updated_at=now,
        )
        session.add(exam)
        session.flush()
        assert exam.id is not None

        passage_id_map: dict[int, int] = {}
        for idx, p in enumerate(parsed.passages):
            passage = Passage(
                exam_id=exam.id,
                part=p.part,
                passage_order=p.passage_order,
                title=p.title,
                content=p.content,
            )
            session.add(passage)
            session.flush()
            assert passage.id is not None
            passage_id_map[idx] = passage.id

        for pq in parsed.questions:
            q = Question(
                exam_id=exam.id,
                passage_id=passage_id_map[pq.passage_index] if pq.passage_index is not None else None,
                part=pq.part,
                question_number=pq.question_number,
                question_text=pq.question_text,
                correct_option=pq.correct_option,
                hint=pq.hint,
                allow_shuffle_question=pq.allow_shuffle_question,
                allow_shuffle_answers=pq.allow_shuffle_answers,
            )
            session.add(q)
            session.flush()
            assert q.id is not None

            for opt_key in ("A", "B", "C", "D"):
                session.add(
                    Choice(
                        question_id=q.id,
                        option_key=opt_key,
                        option_text=pq.options[opt_key],
                    )
                )

        session.commit()
        session.refresh(exam)
    except Exception as exc:
        session.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Lỗi khi lưu CSDL, đã rollback toàn bộ: {exc}",
        )

    return {
        "message": f"Import đề thi '{exam.title}' thành công ({exam.total_questions} câu hỏi).",
        "exam": _build_exam_summary(session, exam).model_dump(mode="json"),
    }


@router.get("/{exam_id}", response_model=ExamDetailDTO)
def get_exam_detail(exam_id: int, session: SessionDep) -> ExamDetailDTO:
    exam = session.get(Exam, exam_id)
    if not exam:
        raise HTTPException(status_code=404, detail="Không tìm thấy đề thi.")

    passages = list(
        session.exec(
            select(Passage)
            .where(Passage.exam_id == exam_id)
            .order_by(Passage.part, Passage.passage_order)
        ).all()
    )
    questions = list(
        session.exec(
            select(Question)
            .where(Question.exam_id == exam_id)
            .order_by(Question.question_number)
        ).all()
    )
    q_ids = [q.id for q in questions if q.id is not None]
    choices = list(session.exec(select(Choice).where(Choice.question_id.in_(q_ids))).all()) if q_ids else []
    choices_by_q: dict[int, list[Choice]] = {}
    for ch in choices:
        choices_by_q.setdefault(ch.question_id, []).append(ch)

    return ExamDetailDTO(
        id=exam.id,  # type: ignore[arg-type]
        title=exam.title,
        description=exam.description,
        duration_minutes=exam.duration_minutes,
        total_questions=exam.total_questions,
        is_published=exam.is_published,
        source_filename=exam.source_filename,
        tag_prefix=exam.tag_prefix,
        passages=[
            PassageDTO(
                id=p.id,  # type: ignore[arg-type]
                part=p.part,
                passage_order=p.passage_order,
                title=p.title,
                content=p.content,
                image_url=p.image_url,
            )
            for p in passages
        ],
        questions=[
            QuestionLecturerDTO(
                id=q.id,  # type: ignore[arg-type]
                passage_id=q.passage_id,
                part=q.part,
                question_number=q.question_number,
                question_text=q.question_text,
                correct_option=q.correct_option,
                hint=q.hint,
                allow_shuffle_question=q.allow_shuffle_question,
                allow_shuffle_answers=q.allow_shuffle_answers,
                choices=[
                    ChoiceDTO(option_key=c.option_key, option_text=c.option_text)
                    for c in sorted(choices_by_q.get(q.id, []), key=lambda x: x.option_key)
                ],
            )
            for q in questions
            if q.id is not None
        ],
    )


@router.put("/{exam_id}", response_model=ExamSummaryDTO)
def update_exam(exam_id: int, body: ExamUpdateRequest, session: SessionDep) -> ExamSummaryDTO:
    exam = session.get(Exam, exam_id)
    if not exam:
        raise HTTPException(status_code=404, detail="Không tìm thấy đề thi.")

    if body.title is not None and body.title.strip():
        exam.title = body.title.strip()
    if body.description is not None:
        exam.description = body.description.strip()
    if body.duration_minutes is not None:
        exam.duration_minutes = body.duration_minutes
    exam.updated_at = datetime.now(UTC)

    session.add(exam)
    session.commit()
    session.refresh(exam)
    return _build_exam_summary(session, exam)


@router.put("/{exam_id}/passages/{passage_id}", response_model=PassageDTO)
def update_passage(
    exam_id: int, passage_id: int, body: PassageUpdateRequest, session: SessionDep
) -> PassageDTO:
    passage = session.get(Passage, passage_id)
    if not passage or passage.exam_id != exam_id:
        raise HTTPException(status_code=404, detail="Không tìm thấy đoạn văn.")

    if body.title is not None and body.title.strip():
        passage.title = body.title.strip()
    if body.content is not None and body.content.strip():
        passage.content = body.content.strip()

    session.add(passage)
    exam = session.get(Exam, exam_id)
    if exam:
        exam.updated_at = datetime.now(UTC)
        session.add(exam)
    session.commit()
    session.refresh(passage)
    return PassageDTO(
        id=passage.id,  # type: ignore[arg-type]
        part=passage.part,
        passage_order=passage.passage_order,
        title=passage.title,
        content=passage.content,
        image_url=passage.image_url,
    )


@router.put("/{exam_id}/questions/{question_id}", response_model=QuestionLecturerDTO)
def update_question(
    exam_id: int, question_id: int, body: QuestionUpdateRequest, session: SessionDep
) -> QuestionLecturerDTO:
    q = session.get(Question, question_id)
    if not q or q.exam_id != exam_id:
        raise HTTPException(status_code=404, detail="Không tìm thấy câu hỏi.")

    if body.question_text is not None and body.question_text.strip():
        q.question_text = body.question_text.strip()
    if body.correct_option is not None:
        ans = body.correct_option.strip().upper()
        if ans not in ("A", "B", "C", "D"):
            raise HTTPException(status_code=422, detail="Đáp án đúng phải là A, B, C hoặc D.")
        q.correct_option = ans
    if body.hint is not None:
        q.hint = body.hint.strip()
    if body.allow_shuffle_question is not None:
        q.allow_shuffle_question = body.allow_shuffle_question
    if body.allow_shuffle_answers is not None:
        q.allow_shuffle_answers = body.allow_shuffle_answers

    session.add(q)

    existing_choices = list(session.exec(select(Choice).where(Choice.question_id == question_id)).all())
    choice_map = {c.option_key: c for c in existing_choices}
    if body.choices:
        for k, v in body.choices.items():
            key = k.strip().upper()
            if key in choice_map and v.strip():
                choice_map[key].option_text = v.strip()
                session.add(choice_map[key])

    exam = session.get(Exam, exam_id)
    if exam:
        exam.updated_at = datetime.now(UTC)
        session.add(exam)
    session.commit()
    session.refresh(q)

    refreshed_choices = sorted(
        list(session.exec(select(Choice).where(Choice.question_id == question_id)).all()),
        key=lambda c: c.option_key,
    )
    return QuestionLecturerDTO(
        id=q.id,  # type: ignore[arg-type]
        passage_id=q.passage_id,
        part=q.part,
        question_number=q.question_number,
        question_text=q.question_text,
        correct_option=q.correct_option,
        hint=q.hint,
        allow_shuffle_question=q.allow_shuffle_question,
        allow_shuffle_answers=q.allow_shuffle_answers,
        choices=[ChoiceDTO(option_key=c.option_key, option_text=c.option_text) for c in refreshed_choices],
    )


@router.patch("/{exam_id}/publish", response_model=ExamSummaryDTO)
def toggle_publish_exam(
    exam_id: int, body: PublishToggleRequest, session: SessionDep
) -> ExamSummaryDTO:
    exam = session.get(Exam, exam_id)
    if not exam:
        raise HTTPException(status_code=404, detail="Không tìm thấy đề thi.")

    exam.is_published = body.is_published
    exam.updated_at = datetime.now(UTC)
    session.add(exam)
    session.commit()
    session.refresh(exam)
    return _build_exam_summary(session, exam)


@router.delete("/{exam_id}", response_model=Message)
def delete_exam(exam_id: int, session: SessionDep) -> Message:
    exam = session.get(Exam, exam_id)
    if not exam:
        raise HTTPException(status_code=404, detail="Không tìm thấy đề thi.")

    # Explicit safe deletion order for both SQL Server (NO ACTION FKs) and SQLite
    attempts = list(session.exec(select(ExamAttempt).where(ExamAttempt.exam_id == exam_id)).all())
    attempt_ids = [a.id for a in attempts if a.id is not None]
    if attempt_ids:
        for aa in session.exec(select(AttemptAnswer).where(AttemptAnswer.attempt_id.in_(attempt_ids))).all():
            session.delete(aa)
    for a in attempts:
        session.delete(a)

    questions = list(session.exec(select(Question).where(Question.exam_id == exam_id)).all())
    q_ids = [q.id for q in questions if q.id is not None]
    if q_ids:
        for ch in session.exec(select(Choice).where(Choice.question_id.in_(q_ids))).all():
            session.delete(ch)
    for q in questions:
        session.delete(q)

    for p in session.exec(select(Passage).where(Passage.exam_id == exam_id)).all():
        session.delete(p)

    session.delete(exam)
    session.commit()
    return Message(message="Đã xóa đề thi thành công.")


@router.get("/{exam_id}/statistics", response_model=ExamStatisticsDTO)
def get_exam_statistics(exam_id: int, session: SessionDep) -> ExamStatisticsDTO:
    exam = session.get(Exam, exam_id)
    if not exam:
        raise HTTPException(status_code=404, detail="Không tìm thấy đề thi.")
    return compute_exam_statistics(session, exam)
