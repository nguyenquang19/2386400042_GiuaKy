import uuid
from datetime import UTC, datetime
from typing import Optional

from pydantic import EmailStr
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlmodel import Field, Relationship, SQLModel


def get_datetime_utc() -> datetime:
    return datetime.now(UTC)


# =====================================================================
# Template Auth / User Models (adapted for SQL Server: table "users")
# =====================================================================

class UserBase(SQLModel):
    email: EmailStr = Field(unique=True, index=True, max_length=255)
    is_active: bool = True
    is_superuser: bool = False
    full_name: str | None = Field(default=None, max_length=255)


class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=128)


class UserRegister(SQLModel):
    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=255)


class UserUpdate(SQLModel):
    email: EmailStr | None = Field(default=None, max_length=255)
    is_active: bool | None = None
    is_superuser: bool | None = None
    full_name: str | None = Field(default=None, max_length=255)
    password: str | None = Field(default=None, min_length=8, max_length=128)


class UserUpdateMe(SQLModel):
    full_name: str | None = Field(default=None, max_length=255)
    email: EmailStr | None = Field(default=None, max_length=255)


class UpdatePassword(SQLModel):
    current_password: str = Field(min_length=8, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)


class User(UserBase, table=True):
    __tablename__ = "users"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    hashed_password: str
    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
    items: list["Item"] = Relationship(back_populates="owner", cascade_delete=True)


class UserPublic(UserBase):
    id: uuid.UUID
    created_at: datetime | None = None


class UsersPublic(SQLModel):
    data: list[UserPublic]
    count: int


class ItemBase(SQLModel):
    title: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=255)


class ItemCreate(ItemBase):
    pass


class ItemUpdate(SQLModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=255)


class Item(ItemBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
    owner_id: uuid.UUID = Field(
        foreign_key="users.id", nullable=False, ondelete="CASCADE"
    )
    owner: Optional[User] = Relationship(back_populates="items")


class ItemPublic(ItemBase):
    id: uuid.UUID
    owner_id: uuid.UUID
    created_at: datetime | None = None


class ItemsPublic(SQLModel):
    data: list[ItemPublic]
    count: int


class Message(SQLModel):
    message: str


class Token(SQLModel):
    access_token: str
    token_type: str = "bearer"


class TokenPayload(SQLModel):
    sub: str | None = None


class NewPassword(SQLModel):
    token: str
    new_password: str = Field(min_length=8, max_length=128)


# =====================================================================
# TOEIC Reading Domain Models (1:1 with database/schema_sqlserver.sql)
# =====================================================================

class Exam(SQLModel, table=True):
    __tablename__ = "exams"

    id: int | None = Field(default=None, primary_key=True)
    title: str = Field(max_length=255)
    description: str | None = Field(default=None, sa_column=Column(Text, nullable=True))
    duration_minutes: int = Field(default=75)
    total_questions: int = Field(default=0)
    is_published: bool = Field(default=False)
    source_filename: str | None = Field(default=None, max_length=255)
    tag_prefix: str = Field(default="2386400042", max_length=50)
    created_at: datetime = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
    updated_at: datetime = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )


class Passage(SQLModel, table=True):
    __tablename__ = "passages"

    id: int | None = Field(default=None, primary_key=True)
    exam_id: int = Field(
        sa_column=Column(Integer, ForeignKey("exams.id", ondelete="CASCADE"), nullable=False, index=True)
    )
    part: int = Field(nullable=False)  # 6 or 7
    passage_order: int = Field(default=1)
    title: str = Field(max_length=255)
    content: str = Field(sa_column=Column(Text, nullable=False))
    image_url: str | None = Field(default=None, max_length=500)


class Question(SQLModel, table=True):
    __tablename__ = "questions"
    __table_args__ = (UniqueConstraint("exam_id", "question_number", name="UQ_questions_exam_num"),)

    id: int | None = Field(default=None, primary_key=True)
    exam_id: int = Field(
        sa_column=Column(Integer, ForeignKey("exams.id", ondelete="CASCADE"), nullable=False, index=True)
    )
    passage_id: int | None = Field(
        default=None,
        sa_column=Column(Integer, ForeignKey("passages.id", ondelete="NO ACTION"), nullable=True, index=True),
    )
    part: int = Field(nullable=False)  # 5, 6, or 7
    question_number: int = Field(nullable=False)
    question_text: str = Field(sa_column=Column(Text, nullable=False))
    correct_option: str = Field(sa_column=Column(String(1), nullable=False))
    hint: str = Field(default="", sa_column=Column(Text, nullable=False))
    allow_shuffle_question: bool = Field(default=False)
    allow_shuffle_answers: bool = Field(default=True)


class Choice(SQLModel, table=True):
    __tablename__ = "choices"
    __table_args__ = (UniqueConstraint("question_id", "option_key", name="UQ_choices_question_key"),)

    id: int | None = Field(default=None, primary_key=True)
    question_id: int = Field(
        sa_column=Column(Integer, ForeignKey("questions.id", ondelete="CASCADE"), nullable=False, index=True)
    )
    option_key: str = Field(sa_column=Column(String(1), nullable=False))  # A, B, C, D
    option_text: str = Field(sa_column=Column(Text, nullable=False))


class ExamAttempt(SQLModel, table=True):
    __tablename__ = "exam_attempts"

    id: int | None = Field(default=None, primary_key=True)
    exam_id: int = Field(
        sa_column=Column(Integer, ForeignKey("exams.id", ondelete="CASCADE"), nullable=False, index=True)
    )
    student_code: str = Field(max_length=50)
    student_name: str = Field(max_length=255)
    status: str = Field(default="in_progress", max_length=20)
    started_at: datetime = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )
    expires_at: datetime = Field(sa_type=DateTime(timezone=True))  # type: ignore
    submitted_at: datetime | None = Field(
        default=None, sa_type=DateTime(timezone=True)  # type: ignore
    )
    correct_count: int = Field(default=0)
    wrong_count: int = Field(default=0)
    skipped_count: int = Field(default=0)
    score: float = Field(default=0.0)
    estimated_toeic: int = Field(default=5)
    paper_order_json: str | None = Field(default=None, sa_column=Column(Text, nullable=True))


class AttemptAnswer(SQLModel, table=True):
    __tablename__ = "attempt_answers"
    __table_args__ = (UniqueConstraint("attempt_id", "question_id", name="UQ_attempt_answers_pair"),)

    id: int | None = Field(default=None, primary_key=True)
    attempt_id: int = Field(
        sa_column=Column(Integer, ForeignKey("exam_attempts.id", ondelete="CASCADE"), nullable=False, index=True)
    )
    question_id: int = Field(
        sa_column=Column(Integer, ForeignKey("questions.id", ondelete="NO ACTION"), nullable=False, index=True)
    )
    selected_option: str | None = Field(default=None, sa_column=Column(String(1), nullable=True))
    is_correct: bool = Field(default=False)
    updated_at: datetime = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),  # type: ignore
    )


# =====================================================================
# API DTO Schemas
# =====================================================================

class ChoiceDTO(SQLModel):
    option_key: str
    option_text: str


class QuestionLecturerDTO(SQLModel):
    id: int
    passage_id: int | None = None
    part: int
    question_number: int
    question_text: str
    correct_option: str
    hint: str
    allow_shuffle_question: bool
    allow_shuffle_answers: bool
    choices: list[ChoiceDTO]


class PassageDTO(SQLModel):
    id: int
    part: int
    passage_order: int
    title: str
    content: str
    image_url: str | None = None


class ExamSummaryDTO(SQLModel):
    id: int
    title: str
    description: str | None = None
    duration_minutes: int
    total_questions: int
    is_published: bool
    source_filename: str | None = None
    attempt_count: int = 0
    avg_score: float = 0.0
    part5_count: int = 0
    part6_count: int = 0
    part7_count: int = 0
    created_at: datetime
    updated_at: datetime


class ExamDetailDTO(SQLModel):
    id: int
    title: str
    description: str | None = None
    duration_minutes: int
    total_questions: int
    is_published: bool
    source_filename: str | None = None
    tag_prefix: str
    passages: list[PassageDTO]
    questions: list[QuestionLecturerDTO]


class ExamUpdateRequest(SQLModel):
    title: str | None = None
    description: str | None = None
    duration_minutes: int | None = Field(default=None, gt=0, le=240)


class PassageUpdateRequest(SQLModel):
    title: str | None = None
    content: str | None = None


class QuestionUpdateRequest(SQLModel):
    question_text: str | None = None
    choices: dict[str, str] | None = None
    correct_option: str | None = None
    hint: str | None = None
    allow_shuffle_question: bool | None = None
    allow_shuffle_answers: bool | None = None


class PublishToggleRequest(SQLModel):
    is_published: bool


class TopMissedQuestionDTO(SQLModel):
    rank: int
    question_id: int
    question_number: int
    part: int
    question_text: str
    correct_option: str
    total_attempts: int
    missed_count: int
    wrong_count: int
    skipped_count: int
    missed_rate_pct: float


class PartAccuracyDTO(SQLModel):
    part: int
    total_questions: int
    accuracy_pct: float


class ExamStatisticsDTO(SQLModel):
    exam_id: int
    exam_title: str
    total_attempts: int
    avg_score: float
    avg_correct: float
    avg_estimated_toeic: float
    part_accuracy: list[PartAccuracyDTO]
    top_missed_questions: list[TopMissedQuestionDTO]


class OverviewStatisticsDTO(SQLModel):
    total_exams: int
    published_exams: int
    total_attempts: int
    overall_avg_score: float
    exams: list[ExamSummaryDTO]


# Student DTOs
class StudentExamDTO(SQLModel):
    id: int
    title: str
    description: str | None = None
    duration_minutes: int
    total_questions: int


class StartExamRequest(SQLModel):
    student_code: str = Field(min_length=1, max_length=50)
    student_name: str = Field(min_length=1, max_length=255)


class StudentChoiceDTO(SQLModel):
    option_key: str  # canonical key (A/B/C/D) sent back on submit
    display_label: str  # A, B, C, D shown to student (may be shuffled)
    option_text: str


class StudentQuestionDTO(SQLModel):
    id: int
    passage_id: int | None = None
    part: int
    question_number: int
    display_order: int
    question_text: str
    choices: list[StudentChoiceDTO]


class StartExamResponse(SQLModel):
    attempt_id: int
    exam_id: int
    exam_title: str
    student_code: str
    student_name: str
    duration_minutes: int
    total_questions: int
    started_at: datetime
    expires_at: datetime
    passages: list[PassageDTO]
    questions: list[StudentQuestionDTO]
    saved_answers: dict[str, str | None] = {}


class SaveAnswerItem(SQLModel):
    question_id: int
    selected_option: str | None = None


class SaveAnswersRequest(SQLModel):
    answers: list[SaveAnswerItem]


class SubmitExamRequest(SQLModel):
    answers: dict[str, str | None] = {}
    auto_submitted: bool = False


class QuestionReviewDTO(SQLModel):
    question_id: int
    question_number: int
    part: int
    question_text: str
    choices: list[ChoiceDTO]
    selected_option: str | None = None
    correct_option: str
    status: str  # correct, wrong, skipped
    hint: str


class PartResultDTO(SQLModel):
    part: int
    correct: int
    wrong: int
    skipped: int
    total: int


class ExamResultDTO(SQLModel):
    attempt_id: int
    exam_id: int
    exam_title: str
    student_code: str
    student_name: str
    status: str
    started_at: datetime
    submitted_at: datetime | None = None
    total_questions: int
    correct_count: int
    wrong_count: int
    skipped_count: int
    score: float
    estimated_toeic: int
    part_results: list[PartResultDTO]
    reviews: list[QuestionReviewDTO]
