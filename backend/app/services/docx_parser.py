"""Strict parser & validator for TOEIC Reading .docx files using [2386400042_...] tags.

If ANY formatting error is detected (missing tag, missing option, invalid answer,
duplicate/non-sequential question number, unclosed block, Part 6/7 question outside passage),
DocxValidationError is raised with the complete list of errors so the caller rolls back
and saves NOTHING to the database.
"""

from __future__ import annotations

import io
import re
from dataclasses import dataclass, field

from docx import Document

KNOWN_TAGS = {
    "EXAM_TITLE",
    "DURATION",
    "DESCRIPTION",
    "PART",
    "PASSAGE_START",
    "PASSAGE_TITLE",
    "PASSAGE_CONTENT",
    "PASSAGE_END",
    "Q_START",
    "Q_NUM",
    "Q_TEXT",
    "OPT_A",
    "OPT_B",
    "OPT_C",
    "OPT_D",
    "ANSWER",
    "HINT",
    "SHUFFLE_Q",
    "SHUFFLE_A",
    "Q_END",
}

TAG_LINE_RE = re.compile(r"^\[([A-Za-z0-9]+)_([A-Z0-9_]+)\]\s*(.*)$", re.DOTALL)


class DocxValidationError(Exception):
    def __init__(self, errors: list[str]) -> None:
        self.errors = errors
        super().__init__(f"Định dạng file Word không hợp lệ ({len(errors)} lỗi).")


@dataclass
class ParsedQuestion:
    part: int
    question_number: int
    question_text: str
    options: dict[str, str]
    correct_option: str
    hint: str
    allow_shuffle_question: bool
    allow_shuffle_answers: bool
    passage_index: int | None = None


@dataclass
class ParsedPassage:
    part: int
    passage_order: int
    title: str
    content: str


@dataclass
class ParsedExam:
    title: str
    duration_minutes: int
    description: str
    tag_prefix: str
    passages: list[ParsedPassage] = field(default_factory=list)
    questions: list[ParsedQuestion] = field(default_factory=list)


def _parse_bool_flag(val: str, tag_name: str, q_label: str, errors: list[str]) -> bool:
    norm = val.strip().upper()
    if norm in ("YES", "TRUE", "1", "CO", "CÓ"):
        return True
    if norm in ("NO", "FALSE", "0", "KHONG", "KHÔNG"):
        return False
    errors.append(
        f"{q_label}: Giá trị thẻ [{tag_name}] phải là YES hoặc NO (nhận được: '{val}')."
    )
    return False


def parse_toeic_docx(file_bytes: bytes, expected_prefix: str = "2386400042") -> ParsedExam:
    errors: list[str] = []

    try:
        doc = Document(io.BytesIO(file_bytes))
    except Exception as exc:
        raise DocxValidationError(
            [f"Không thể đọc file .docx. Vui lòng kiểm tra định dạng Microsoft Word hợp lệ ({exc})."]
        )

    exam_title: str | None = None
    duration_raw: str | None = None
    description: str = ""
    current_part: int | None = None

    in_passage = False
    passage_buf: dict[str, str] = {}
    current_passage_idx: int | None = None
    passages: list[ParsedPassage] = []

    in_question = False
    q_buf: dict[str, str] = {}
    q_start_line: int = 0
    questions: list[ParsedQuestion] = []

    def _finalize_question() -> None:
        nonlocal in_question, q_buf
        q_num_str = q_buf.get("Q_NUM", "").strip()
        q_label = f"Câu {q_num_str}" if q_num_str else f"Khối câu hỏi (đoạn #{q_start_line})"

        if current_part not in (5, 6, 7):
            errors.append(f"{q_label}: Chưa khai báo [{expected_prefix}_PART] hợp lệ (5, 6 hoặc 7).")
            in_question = False
            q_buf = {}
            return

        q_num = 0
        if not q_num_str:
            errors.append(f"{q_label}: Thiếu thẻ [{expected_prefix}_Q_NUM].")
        elif not q_num_str.isdigit():
            errors.append(f"{q_label}: Số thứ tự câu '{q_num_str}' không phải là số nguyên.")
        else:
            q_num = int(q_num_str)

        q_text = q_buf.get("Q_TEXT", "").strip()
        if not q_text:
            errors.append(f"{q_label}: Thiếu nội dung câu hỏi [{expected_prefix}_Q_TEXT].")

        options: dict[str, str] = {}
        for letter in ("A", "B", "C", "D"):
            tag_key = f"OPT_{letter}"
            if tag_key not in q_buf:
                errors.append(f"{q_label}: Thiếu thẻ phương án [{expected_prefix}_{tag_key}].")
            else:
                opt_val = q_buf[tag_key].strip()
                if not opt_val:
                    errors.append(f"{q_label}: Nội dung phương án [{expected_prefix}_{tag_key}] bị để trống.")
                options[letter] = opt_val

        ans_raw = q_buf.get("ANSWER")
        correct_opt = ""
        if ans_raw is None or not ans_raw.strip():
            errors.append(f"{q_label}: Thiếu thẻ đáp án đúng [{expected_prefix}_ANSWER].")
        else:
            cand = ans_raw.strip().upper()
            if cand not in ("A", "B", "C", "D"):
                errors.append(
                    f"{q_label}: Đáp án [{expected_prefix}_ANSWER] phải là A, B, C hoặc D (nhận được: '{ans_raw.strip()}')."
                )
            else:
                correct_opt = cand

        hint_val = q_buf.get("HINT")
        if hint_val is None or not hint_val.strip():
            errors.append(f"{q_label}: Thiếu thẻ gợi ý trả lời [{expected_prefix}_HINT].")
            hint_clean = ""
        else:
            hint_clean = hint_val.strip()

        shuf_q_raw = q_buf.get("SHUFFLE_Q")
        if shuf_q_raw is None or not shuf_q_raw.strip():
            errors.append(f"{q_label}: Thiếu thẻ cho phép hoán vị câu hỏi [{expected_prefix}_SHUFFLE_Q].")
            shuf_q = False
        else:
            shuf_q = _parse_bool_flag(shuf_q_raw, f"{expected_prefix}_SHUFFLE_Q", q_label, errors)

        shuf_a_raw = q_buf.get("SHUFFLE_A")
        if shuf_a_raw is None or not shuf_a_raw.strip():
            errors.append(f"{q_label}: Thiếu thẻ cho phép hoán vị đáp án [{expected_prefix}_SHUFFLE_A].")
            shuf_a = True
        else:
            shuf_a = _parse_bool_flag(shuf_a_raw, f"{expected_prefix}_SHUFFLE_A", q_label, errors)

        p_idx: int | None = None
        if current_part in (6, 7):
            if current_passage_idx is None:
                errors.append(
                    f"{q_label}: Câu hỏi thuộc Part {current_part} bắt buộc phải đi kèm đoạn văn [{expected_prefix}_PASSAGE_START]...[PASSAGE_END]."
                )
            else:
                p_idx = current_passage_idx

        questions.append(
            ParsedQuestion(
                part=current_part,
                question_number=q_num,
                question_text=q_text,
                options=options,
                correct_option=correct_opt,
                hint=hint_clean,
                allow_shuffle_question=shuf_q,
                allow_shuffle_answers=shuf_a,
                passage_index=p_idx,
            )
        )
        in_question = False
        q_buf = {}

    last_passage_tag: str | None = None
    last_question_tag: str | None = None

    for idx, para in enumerate(doc.paragraphs, start=1):
        text = para.text.strip()
        if not text:
            continue

        match = TAG_LINE_RE.match(text)
        if not match:
            # Handle multi-line continuations inside PASSAGE_CONTENT or Q_TEXT/HINT
            if in_passage and last_passage_tag == "PASSAGE_CONTENT":
                passage_buf["PASSAGE_CONTENT"] = passage_buf.get("PASSAGE_CONTENT", "") + "\n" + text
            elif in_question and last_question_tag in ("Q_TEXT", "HINT", "OPT_A", "OPT_B", "OPT_C", "OPT_D"):
                q_buf[last_question_tag] = q_buf.get(last_question_tag, "") + "\n" + text
            elif text.startswith("[") and "]" in text:
                errors.append(f"Đoạn #{idx}: Thẻ không đúng định dạng chuẩn [{expected_prefix}_...]: '{text[:60]}'.")
            continue

        prefix, tag_name, value = match.group(1), match.group(2), match.group(3).strip()

        if prefix != expected_prefix:
            errors.append(
                f"Đoạn #{idx}: Tiền tố thẻ '{prefix}' không khớp mã sinh viên '{expected_prefix}' tại [{prefix}_{tag_name}]."
            )
            continue

        if tag_name not in KNOWN_TAGS:
            errors.append(f"Đoạn #{idx}: Không nhận diện được thẻ [{prefix}_{tag_name}].")
            continue

        if tag_name == "EXAM_TITLE":
            exam_title = value
        elif tag_name == "DURATION":
            duration_raw = value
        elif tag_name == "DESCRIPTION":
            description = value
        elif tag_name == "PART":
            if in_question:
                errors.append(f"Đoạn #{idx}: Gặp [{prefix}_PART] khi câu hỏi trước chưa đóng [{prefix}_Q_END].")
                _finalize_question()
            if value not in ("5", "6", "7"):
                errors.append(f"Đoạn #{idx}: Giá trị [{prefix}_PART] phải là 5, 6 hoặc 7 (nhận được: '{value}').")
            else:
                current_part = int(value)
                current_passage_idx = None
        elif tag_name == "PASSAGE_START":
            if in_passage:
                errors.append(f"Đoạn #{idx}: Gặp [{prefix}_PASSAGE_START] mới khi đoạn văn trước chưa đóng [{prefix}_PASSAGE_END].")
            in_passage = True
            passage_buf = {}
            last_passage_tag = None
        elif tag_name in ("PASSAGE_TITLE", "PASSAGE_CONTENT"):
            if not in_passage:
                errors.append(f"Đoạn #{idx}: Thẻ [{prefix}_{tag_name}] nằm ngoài khối PASSAGE_START/PASSAGE_END.")
            else:
                passage_buf[tag_name] = value
                last_passage_tag = tag_name
        elif tag_name == "PASSAGE_END":
            if not in_passage:
                errors.append(f"Đoạn #{idx}: Gặp [{prefix}_PASSAGE_END] nhưng chưa mở [{prefix}_PASSAGE_START].")
            else:
                p_title = passage_buf.get("PASSAGE_TITLE", "").strip()
                p_content = passage_buf.get("PASSAGE_CONTENT", "").strip()
                if not p_title:
                    errors.append(f"Đoạn #{idx}: Đoạn văn thiếu tiêu đề [{prefix}_PASSAGE_TITLE].")
                if not p_content:
                    errors.append(f"Đoạn #{idx}: Đoạn văn thiếu nội dung [{prefix}_PASSAGE_CONTENT].")
                if current_part not in (6, 7):
                    errors.append(f"Đoạn #{idx}: Đoạn văn chỉ được đặt trong Part 6 hoặc Part 7.")
                passages.append(
                    ParsedPassage(
                        part=current_part if current_part in (6, 7) else 7,
                        passage_order=len(passages) + 1,
                        title=p_title or f"Passage {len(passages) + 1}",
                        content=p_content,
                    )
                )
                current_passage_idx = len(passages) - 1
                in_passage = False
                passage_buf = {}
                last_passage_tag = None
        elif tag_name == "Q_START":
            if in_question:
                errors.append(f"Đoạn #{idx}: Gặp [{prefix}_Q_START] mới khi câu hỏi trước chưa đóng [{prefix}_Q_END].")
                _finalize_question()
            in_question = True
            q_buf = {}
            q_start_line = idx
            last_question_tag = None
        elif tag_name == "Q_END":
            if not in_question:
                errors.append(f"Đoạn #{idx}: Gặp [{prefix}_Q_END] nhưng chưa mở [{prefix}_Q_START].")
            else:
                _finalize_question()
                last_question_tag = None
        else:
            if not in_question:
                errors.append(f"Đoạn #{idx}: Thẻ [{prefix}_{tag_name}] nằm ngoài khối Q_START/Q_END.")
            else:
                q_buf[tag_name] = value
                last_question_tag = tag_name

    if in_passage:
        errors.append(f"Cuối file: Khối [{expected_prefix}_PASSAGE_START] chưa được đóng bằng [{expected_prefix}_PASSAGE_END].")
    if in_question:
        errors.append(f"Cuối file: Khối [{expected_prefix}_Q_START] (đoạn #{q_start_line}) chưa được đóng bằng [{expected_prefix}_Q_END].")
        _finalize_question()

    # Validate exam-level metadata
    if not exam_title or not exam_title.strip():
        errors.append(f"Thiếu thẻ tên đề thi [{expected_prefix}_EXAM_TITLE].")

    duration_minutes = 75
    if duration_raw is None or not duration_raw.strip():
        errors.append(f"Thiếu thẻ thời gian làm bài [{expected_prefix}_DURATION].")
    elif not duration_raw.strip().isdigit() or int(duration_raw.strip()) <= 0:
        errors.append(f"Giá trị [{expected_prefix}_DURATION] phải là số nguyên dương (nhận được: '{duration_raw}').")
    else:
        duration_minutes = int(duration_raw.strip())

    if not questions:
        errors.append("File Word không chứa câu hỏi nào hợp lệ.")
    else:
        # Validate no duplicate & strictly sequential question numbers
        seen: set[int] = set()
        valid_nums = [q.question_number for q in questions if q.question_number > 0]
        for n in valid_nums:
            if n in seen:
                errors.append(f"Trùng lặp số thứ tự câu hỏi: Câu {n}.")
            seen.add(n)

        if valid_nums and len(valid_nums) == len(questions):
            expected_seq = list(range(valid_nums[0], valid_nums[0] + len(valid_nums)))
            for idx_pos, (actual, expected_num) in enumerate(zip(valid_nums, expected_seq), start=1):
                if actual != expected_num:
                    errors.append(
                        f"Sai số thứ tự câu hỏi tại vị trí thứ {idx_pos}: nhận Câu {actual}, mong đợi Câu {expected_num}."
                    )
                    break

    if errors:
        raise DocxValidationError(errors)

    return ParsedExam(
        title=exam_title.strip(),  # type: ignore[union-attr]
        duration_minutes=duration_minutes,
        description=description.strip(),
        tag_prefix=expected_prefix,
        passages=passages,
        questions=questions,
    )
