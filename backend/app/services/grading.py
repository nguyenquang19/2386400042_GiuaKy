"""Grading, shuffling, and analytics services for TOEIC Reading exams."""

from __future__ import annotations

import json
import random
from datetime import UTC, datetime

from sqlmodel import Session, select

from app.models import (
    AttemptAnswer,
    Choice,
    ChoiceDTO,
    Exam,
    ExamAttempt,
    ExamResultDTO,
    ExamStatisticsDTO,
    PartAccuracyDTO,
    PartResultDTO,
    Passage,
    PassageDTO,
    Question,
    QuestionReviewDTO,
    StudentChoiceDTO,
    StudentQuestionDTO,
    TopMissedQuestionDTO,
)

OPTION_LABELS = ("A", "B", "C", "D")


def estimate_toeic_reading_score(correct_count: int, total_questions: int) -> int:
    """Convert raw correct ratio to approximate TOEIC Reading score (5–495)."""
    if total_questions <= 0:
        return 5
    ratio = max(0.0, min(1.0, correct_count / total_questions))
    raw = round((5 + ratio * 490) / 5) * 5
    return int(max(5, min(495, raw)))


def build_student_paper(
    passages: list[Passage],
    questions: list[Question],
    choices_by_q: dict[int, list[Choice]],
) -> tuple[list[PassageDTO], list[StudentQuestionDTO], dict]:
    """Build student exam paper honoring allow_shuffle_question & allow_shuffle_answers.

    - Part 5 questions with allow_shuffle_question=True are shuffled among themselves.
    - Part 6 & Part 7 keep passage grouping intact so dependent questions never separate.
    - Questions with allow_shuffle_answers=True shuffle option display order while keeping
      canonical option_key (A/B/C/D) for accurate grading.
    """
    ordered_passages = sorted(passages, key=lambda p: (p.part, p.passage_order, p.id or 0))
    p5_questions = sorted([q for q in questions if q.part == 5], key=lambda q: q.question_number)
    p6_questions = sorted([q for q in questions if q.part == 6], key=lambda q: q.question_number)
    p7_questions = sorted([q for q in questions if q.part == 7], key=lambda q: q.question_number)

    # Shuffle only Part 5 questions marked allow_shuffle_question=True
    shufflable_indices = [i for i, q in enumerate(p5_questions) if q.allow_shuffle_question]
    shufflable_items = [p5_questions[i] for i in shufflable_indices]
    random.shuffle(shufflable_items)
    for pos, q_item in zip(shufflable_indices, shufflable_items):
        p5_questions[pos] = q_item

    ordered_questions = p5_questions + p6_questions + p7_questions

    student_questions: list[StudentQuestionDTO] = []
    paper_meta: dict = {"question_ids": [], "choice_orders": {}}

    for display_idx, q in enumerate(ordered_questions, start=1):
        assert q.id is not None
        raw_choices = sorted(choices_by_q.get(q.id, []), key=lambda c: c.option_key)
        if q.allow_shuffle_answers and len(raw_choices) == 4:
            shuffled = raw_choices[:]
            random.shuffle(shuffled)
        else:
            shuffled = raw_choices

        student_choices = [
            StudentChoiceDTO(
                option_key=ch.option_key,
                display_label=OPTION_LABELS[i] if i < 4 else ch.option_key,
                option_text=ch.option_text,
            )
            for i, ch in enumerate(shuffled)
        ]
        paper_meta["question_ids"].append(q.id)
        paper_meta["choice_orders"][str(q.id)] = [ch.option_key for ch in shuffled]

        student_questions.append(
            StudentQuestionDTO(
                id=q.id,
                passage_id=q.passage_id,
                part=q.part,
                question_number=q.question_number,
                display_order=display_idx,
                question_text=q.question_text,
                choices=student_choices,
            )
        )

    passage_dtos = [
        PassageDTO(
            id=p.id,  # type: ignore[arg-type]
            part=p.part,
            passage_order=p.passage_order,
            title=p.title,
            content=p.content,
            image_url=p.image_url,
        )
        for p in ordered_passages
    ]
    return passage_dtos, student_questions, paper_meta


def build_result_dto(
    session: Session,
    attempt: ExamAttempt,
    exam: Exam,
) -> ExamResultDTO:
    assert attempt.id is not None and exam.id is not None

    questions = list(
        session.exec(
            select(Question)
            .where(Question.exam_id == exam.id)
            .order_by(Question.question_number)
        ).all()
    )
    q_ids = [q.id for q in questions if q.id is not None]
    choices = list(session.exec(select(Choice).where(Choice.question_id.in_(q_ids))).all()) if q_ids else []
    choices_by_q: dict[int, list[Choice]] = {}
    for ch in choices:
        choices_by_q.setdefault(ch.question_id, []).append(ch)

    answers = list(
        session.exec(select(AttemptAnswer).where(AttemptAnswer.attempt_id == attempt.id)).all()
    )
    ans_by_q: dict[int, str | None] = {a.question_id: a.selected_option for a in answers}

    part_stats: dict[int, dict[str, int]] = {
        5: {"correct": 0, "wrong": 0, "skipped": 0, "total": 0},
        6: {"correct": 0, "wrong": 0, "skipped": 0, "total": 0},
        7: {"correct": 0, "wrong": 0, "skipped": 0, "total": 0},
    }
    reviews: list[QuestionReviewDTO] = []

    for q in questions:
        assert q.id is not None
        selected = ans_by_q.get(q.id)
        if selected is None:
            st = "skipped"
        elif selected.upper() == q.correct_option.upper():
            st = "correct"
        else:
            st = "wrong"

        bucket = part_stats.setdefault(q.part, {"correct": 0, "wrong": 0, "skipped": 0, "total": 0})
        bucket["total"] += 1
        bucket[st] += 1

        q_choices = sorted(choices_by_q.get(q.id, []), key=lambda c: c.option_key)
        reviews.append(
            QuestionReviewDTO(
                question_id=q.id,
                question_number=q.question_number,
                part=q.part,
                question_text=q.question_text,
                choices=[ChoiceDTO(option_key=c.option_key, option_text=c.option_text) for c in q_choices],
                selected_option=selected,
                correct_option=q.correct_option,
                status=st,
                hint=q.hint,
            )
        )

    part_results = [
        PartResultDTO(
            part=p,
            correct=part_stats[p]["correct"],
            wrong=part_stats[p]["wrong"],
            skipped=part_stats[p]["skipped"],
            total=part_stats[p]["total"],
        )
        for p in (5, 6, 7)
        if part_stats[p]["total"] > 0
    ]

    return ExamResultDTO(
        attempt_id=attempt.id,
        exam_id=exam.id,
        exam_title=exam.title,
        student_code=attempt.student_code,
        student_name=attempt.student_name,
        status=attempt.status,
        started_at=attempt.started_at,
        submitted_at=attempt.submitted_at,
        total_questions=len(questions),
        correct_count=attempt.correct_count,
        wrong_count=attempt.wrong_count,
        skipped_count=attempt.skipped_count,
        score=round(float(attempt.score), 2),
        estimated_toeic=attempt.estimated_toeic,
        part_results=part_results,
        reviews=reviews,
    )


def grade_attempt(
    session: Session,
    attempt: ExamAttempt,
    exam: Exam,
    incoming_answers: dict[str, str | None],
    auto_submitted: bool = False,
) -> ExamResultDTO:
    assert attempt.id is not None and exam.id is not None

    questions = list(
        session.exec(
            select(Question)
            .where(Question.exam_id == exam.id)
            .order_by(Question.question_number)
        ).all()
    )
    existing_rows = list(
        session.exec(select(AttemptAnswer).where(AttemptAnswer.attempt_id == attempt.id)).all()
    )
    existing_map: dict[int, AttemptAnswer] = {r.question_id: r for r in existing_rows}

    now = datetime.now(UTC)
    correct_count = 0
    wrong_count = 0
    skipped_count = 0

    for q in questions:
        assert q.id is not None
        q_key = str(q.id)
        if q_key in incoming_answers:
            raw_sel = incoming_answers[q_key]
            selected = raw_sel.strip().upper() if isinstance(raw_sel, str) and raw_sel.strip() else None
            if selected not in OPTION_LABELS:
                selected = None
        elif q.id in existing_map:
            selected = existing_map[q.id].selected_option
        else:
            selected = None

        is_correct = selected is not None and selected == q.correct_option.upper()
        if selected is None:
            skipped_count += 1
        elif is_correct:
            correct_count += 1
        else:
            wrong_count += 1

        if q.id in existing_map:
            row = existing_map[q.id]
            row.selected_option = selected
            row.is_correct = is_correct
            row.updated_at = now
            session.add(row)
        else:
            session.add(
                AttemptAnswer(
                    attempt_id=attempt.id,
                    question_id=q.id,
                    selected_option=selected,
                    is_correct=is_correct,
                    updated_at=now,
                )
            )

    total = len(questions)
    score = round((correct_count * 100.0) / total, 2) if total > 0 else 0.0
    est_toeic = estimate_toeic_reading_score(correct_count, total)

    attempt.correct_count = correct_count
    attempt.wrong_count = wrong_count
    attempt.skipped_count = skipped_count
    attempt.score = score
    attempt.estimated_toeic = est_toeic
    attempt.submitted_at = now
    attempt.status = "auto_submitted" if auto_submitted else "submitted"
    session.add(attempt)
    session.commit()
    session.refresh(attempt)

    return build_result_dto(session, attempt, exam)


def compute_exam_statistics(session: Session, exam: Exam) -> ExamStatisticsDTO:
    assert exam.id is not None

    submitted_attempts = list(
        session.exec(
            select(ExamAttempt).where(
                ExamAttempt.exam_id == exam.id,
                ExamAttempt.status.in_(["submitted", "auto_submitted"]),
            )
        ).all()
    )
    total_attempts = len(submitted_attempts)
    avg_score = round(sum(a.score for a in submitted_attempts) / total_attempts, 2) if total_attempts else 0.0
    avg_correct = round(sum(a.correct_count for a in submitted_attempts) / total_attempts, 2) if total_attempts else 0.0
    avg_toeic = round(sum(a.estimated_toeic for a in submitted_attempts) / total_attempts, 1) if total_attempts else 0.0

    questions = list(
        session.exec(
            select(Question)
            .where(Question.exam_id == exam.id)
            .order_by(Question.question_number)
        ).all()
    )

    attempt_ids = [a.id for a in submitted_attempts if a.id is not None]
    answers = (
        list(session.exec(select(AttemptAnswer).where(AttemptAnswer.attempt_id.in_(attempt_ids))).all())
        if attempt_ids
        else []
    )
    ans_by_q: dict[int, list[AttemptAnswer]] = {}
    for aa in answers:
        ans_by_q.setdefault(aa.question_id, []).append(aa)

    # Part accuracy
    part_totals: dict[int, dict[str, int]] = {
        5: {"q_count": 0, "correct": 0, "total": 0},
        6: {"q_count": 0, "correct": 0, "total": 0},
        7: {"q_count": 0, "correct": 0, "total": 0},
    }
    missed_candidates: list[tuple[int, float, int, TopMissedQuestionDTO]] = []

    for q in questions:
        assert q.id is not None
        q_ans = ans_by_q.get(q.id, [])
        q_total = len(q_ans)
        q_correct = sum(1 for a in q_ans if a.is_correct)
        q_skipped = sum(1 for a in q_ans if a.selected_option is None)
        q_wrong = sum(1 for a in q_ans if a.selected_option is not None and not a.is_correct)
        q_missed = q_wrong + q_skipped
        missed_rate = round((q_missed * 100.0) / q_total, 1) if q_total > 0 else 0.0

        p_bucket = part_totals.setdefault(q.part, {"q_count": 0, "correct": 0, "total": 0})
        p_bucket["q_count"] += 1
        p_bucket["correct"] += q_correct
        p_bucket["total"] += q_total

        dto = TopMissedQuestionDTO(
            rank=0,
            question_id=q.id,
            question_number=q.question_number,
            part=q.part,
            question_text=q.question_text,
            correct_option=q.correct_option,
            total_attempts=q_total,
            missed_count=q_missed,
            wrong_count=q_wrong,
            skipped_count=q_skipped,
            missed_rate_pct=missed_rate,
        )
        missed_candidates.append((q_missed, missed_rate, -q.question_number, dto))

    # Sort descending by missed_count, then missed_rate, then ascending question_number
    missed_candidates.sort(key=lambda t: (t[0], t[1], t[2]), reverse=True)
    top_10: list[TopMissedQuestionDTO] = []
    for idx, (_, _, _, dto) in enumerate(missed_candidates[:10], start=1):
        dto.rank = idx
        top_10.append(dto)

    part_accuracy = [
        PartAccuracyDTO(
            part=p,
            total_questions=part_totals[p]["q_count"],
            accuracy_pct=round((part_totals[p]["correct"] * 100.0) / part_totals[p]["total"], 1)
            if part_totals[p]["total"] > 0
            else 0.0,
        )
        for p in (5, 6, 7)
        if part_totals[p]["q_count"] > 0
    ]

    return ExamStatisticsDTO(
        exam_id=exam.id,
        exam_title=exam.title,
        total_attempts=total_attempts,
        avg_score=avg_score,
        avg_correct=avg_correct,
        avg_estimated_toeic=avg_toeic,
        part_accuracy=part_accuracy,
        top_missed_questions=top_10,
    )


def serialize_paper_meta(meta: dict) -> str:
    return json.dumps(meta, ensure_ascii=False)
