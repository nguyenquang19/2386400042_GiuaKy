"""Seed local SQLite/SQL Server DB with TOEIC Reading Test 03 (RC03) if empty."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from datetime import UTC, datetime

from sqlmodel import Session, select

from app.core.config import settings
from app.core.db import engine, init_db
from app.models import Choice, Exam, Passage, Question
from app.services.docx_parser import parse_toeic_docx

DOCX_PATH = Path(__file__).resolve().parent.parent.parent / "docs" / "2386400042_TOEIC_Test03.docx"


def seed() -> None:
    with Session(engine) as session:
        init_db(session)
        existing = session.exec(select(Exam)).first()
        if existing:
            print(f"Database already has exam: {existing.title} (id={existing.id}). Skipping seed.")
            return

        parsed = parse_toeic_docx(DOCX_PATH.read_bytes(), expected_prefix=settings.TAG_PREFIX)
        now = datetime.now(UTC)
        exam = Exam(
            title=parsed.title,
            description=parsed.description,
            duration_minutes=parsed.duration_minutes,
            total_questions=len(parsed.questions),
            is_published=True,  # Published so Flutter app immediately sees it
            source_filename=DOCX_PATH.name,
            tag_prefix=parsed.tag_prefix,
            created_at=now,
            updated_at=now,
        )
        session.add(exam)
        session.flush()
        assert exam.id is not None

        passage_map: dict[int, int] = {}
        for idx, p in enumerate(parsed.passages):
            obj = Passage(
                exam_id=exam.id,
                part=p.part,
                passage_order=p.passage_order,
                title=p.title,
                content=p.content,
            )
            session.add(obj)
            session.flush()
            assert obj.id is not None
            passage_map[idx] = obj.id

        for pq in parsed.questions:
            q = Question(
                exam_id=exam.id,
                passage_id=passage_map[pq.passage_index] if pq.passage_index is not None else None,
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
                session.add(Choice(question_id=q.id, option_key=opt_key, option_text=pq.options[opt_key]))

        session.commit()
        print(f"Seeded exam '{exam.title}' (id={exam.id}, {exam.total_questions} questions, published=True).")


if __name__ == "__main__":
    seed()
