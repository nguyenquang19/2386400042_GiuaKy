-- =====================================================================
-- CƠ SỞ DỮ LIỆU HỆ THỐNG THI TOEIC READING
-- MSSV: 2386400042 - Nguyễn Phan Quang
-- Hệ quản trị CSDL: Microsoft SQL Server (2019+)
-- =====================================================================

IF NOT EXISTS (SELECT name FROM sys.databases WHERE name = N'TOEIC_2386400042')
BEGIN
    CREATE DATABASE [TOEIC_2386400042];
END
GO

USE [TOEIC_2386400042];
GO

-- Xóa các đối tượng theo thứ tự phụ thuộc (nếu cần chạy lại script)
IF OBJECT_ID(N'dbo.vw_TopMissedQuestions', N'V') IS NOT NULL DROP VIEW dbo.vw_TopMissedQuestions;
IF OBJECT_ID(N'dbo.attempt_answers', N'U') IS NOT NULL DROP TABLE dbo.attempt_answers;
IF OBJECT_ID(N'dbo.exam_attempts', N'U') IS NOT NULL DROP TABLE dbo.exam_attempts;
IF OBJECT_ID(N'dbo.choices', N'U') IS NOT NULL DROP TABLE dbo.choices;
IF OBJECT_ID(N'dbo.questions', N'U') IS NOT NULL DROP TABLE dbo.questions;
IF OBJECT_ID(N'dbo.passages', N'U') IS NOT NULL DROP TABLE dbo.passages;
IF OBJECT_ID(N'dbo.exams', N'U') IS NOT NULL DROP TABLE dbo.exams;
IF OBJECT_ID(N'dbo.users', N'U') IS NOT NULL DROP TABLE dbo.users;
GO

-- 1. Bảng người dùng (Giảng viên / Admin / Sinh viên)
CREATE TABLE dbo.users (
    id              UNIQUEIDENTIFIER NOT NULL DEFAULT NEWID() PRIMARY KEY,
    email           NVARCHAR(255)    NOT NULL UNIQUE,
    full_name       NVARCHAR(255)    NULL,
    hashed_password NVARCHAR(255)    NOT NULL,
    is_active       BIT              NOT NULL DEFAULT 1,
    is_superuser    BIT              NOT NULL DEFAULT 0,
    created_at      DATETIMEOFFSET   NOT NULL DEFAULT SYSDATETIMEOFFSET()
);
GO

-- 2. Bảng đề thi (exams)
CREATE TABLE dbo.exams (
    id               INT IDENTITY(1,1) PRIMARY KEY,
    title            NVARCHAR(255)     NOT NULL,
    description      NVARCHAR(MAX)     NULL,
    duration_minutes INT               NOT NULL DEFAULT 75 CHECK (duration_minutes > 0),
    total_questions  INT               NOT NULL DEFAULT 0,
    is_published     BIT               NOT NULL DEFAULT 0,
    source_filename  NVARCHAR(255)     NULL,
    tag_prefix       NVARCHAR(50)      NOT NULL DEFAULT N'2386400042',
    created_at       DATETIMEOFFSET    NOT NULL DEFAULT SYSDATETIMEOFFSET(),
    updated_at       DATETIMEOFFSET    NOT NULL DEFAULT SYSDATETIMEOFFSET()
);
GO

-- 3. Bảng đoạn văn / bài đọc (Level 2: Part 6 & Part 7)
CREATE TABLE dbo.passages (
    id              INT IDENTITY(1,1) PRIMARY KEY,
    exam_id         INT               NOT NULL,
    part            INT               NOT NULL CHECK (part IN (6, 7)),
    passage_order   INT               NOT NULL DEFAULT 1,
    title           NVARCHAR(255)     NOT NULL,
    content         NVARCHAR(MAX)     NOT NULL,
    image_url       NVARCHAR(500)     NULL,
    CONSTRAINT FK_passages_exams FOREIGN KEY (exam_id)
        REFERENCES dbo.exams(id) ON DELETE CASCADE
);
GO

-- 4. Bảng câu hỏi (Level 1: Part 5 độc lập; Level 2: Part 6 & 7 gắn passage_id)
-- Lưu ý: SQL Server không cho phép multiple cascade paths nên FK_questions_passages dùng ON DELETE NO ACTION
CREATE TABLE dbo.questions (
    id                      INT IDENTITY(1,1) PRIMARY KEY,
    exam_id                 INT               NOT NULL,
    passage_id              INT               NULL,
    part                    INT               NOT NULL CHECK (part IN (5, 6, 7)),
    question_number         INT               NOT NULL CHECK (question_number BETWEEN 1 AND 300),
    question_text           NVARCHAR(MAX)     NOT NULL,
    correct_option          CHAR(1)           NOT NULL CHECK (correct_option IN ('A', 'B', 'C', 'D')),
    hint                    NVARCHAR(MAX)     NOT NULL DEFAULT N'',
    allow_shuffle_question  BIT               NOT NULL DEFAULT 0,
    allow_shuffle_answers   BIT               NOT NULL DEFAULT 1,
    CONSTRAINT UQ_questions_exam_num UNIQUE (exam_id, question_number),
    CONSTRAINT FK_questions_exams FOREIGN KEY (exam_id)
        REFERENCES dbo.exams(id) ON DELETE CASCADE,
    CONSTRAINT FK_questions_passages FOREIGN KEY (passage_id)
        REFERENCES dbo.passages(id) ON DELETE NO ACTION
);
GO

-- 5. Bảng 4 lựa chọn đáp án (A/B/C/D)
CREATE TABLE dbo.choices (
    id            INT IDENTITY(1,1) PRIMARY KEY,
    question_id   INT               NOT NULL,
    option_key    CHAR(1)           NOT NULL CHECK (option_key IN ('A', 'B', 'C', 'D')),
    option_text   NVARCHAR(MAX)     NOT NULL,
    CONSTRAINT UQ_choices_question_key UNIQUE (question_id, option_key),
    CONSTRAINT FK_choices_questions FOREIGN KEY (question_id)
        REFERENCES dbo.questions(id) ON DELETE CASCADE
);
GO

-- 6. Bảng lượt làm bài của sinh viên
CREATE TABLE dbo.exam_attempts (
    id               INT IDENTITY(1,1) PRIMARY KEY,
    exam_id          INT               NOT NULL,
    student_code     NVARCHAR(50)      NOT NULL,
    student_name     NVARCHAR(255)     NOT NULL,
    status           NVARCHAR(20)      NOT NULL DEFAULT N'in_progress'
                     CHECK (status IN (N'in_progress', N'submitted', N'auto_submitted')),
    started_at       DATETIMEOFFSET    NOT NULL DEFAULT SYSDATETIMEOFFSET(),
    expires_at       DATETIMEOFFSET    NOT NULL,
    submitted_at     DATETIMEOFFSET    NULL,
    correct_count    INT               NOT NULL DEFAULT 0,
    wrong_count      INT               NOT NULL DEFAULT 0,
    skipped_count    INT               NOT NULL DEFAULT 0,
    score            DECIMAL(5,2)      NOT NULL DEFAULT 0,
    estimated_toeic  INT               NOT NULL DEFAULT 5,
    paper_order_json NVARCHAR(MAX)     NULL,
    CONSTRAINT FK_attempts_exams FOREIGN KEY (exam_id)
        REFERENCES dbo.exams(id) ON DELETE CASCADE
);
GO

-- 7. Bảng chi tiết từng câu trả lời của sinh viên
-- Lưu ý: FK_attempt_answers_questions dùng ON DELETE NO ACTION để tránh Error 1785 multiple cascade paths
CREATE TABLE dbo.attempt_answers (
    id               INT IDENTITY(1,1) PRIMARY KEY,
    attempt_id       INT               NOT NULL,
    question_id      INT               NOT NULL,
    selected_option  CHAR(1)           NULL CHECK (selected_option IS NULL OR selected_option IN ('A', 'B', 'C', 'D')),
    is_correct       BIT               NOT NULL DEFAULT 0,
    updated_at       DATETIMEOFFSET    NOT NULL DEFAULT SYSDATETIMEOFFSET(),
    CONSTRAINT UQ_attempt_answers_pair UNIQUE (attempt_id, question_id),
    CONSTRAINT FK_attempt_answers_attempts FOREIGN KEY (attempt_id)
        REFERENCES dbo.exam_attempts(id) ON DELETE CASCADE,
    CONSTRAINT FK_attempt_answers_questions FOREIGN KEY (question_id)
        REFERENCES dbo.questions(id) ON DELETE NO ACTION
);
GO

-- Indexes tối ưu truy vấn lọc & thống kê
CREATE INDEX IX_passages_exam_part ON dbo.passages (exam_id, part, passage_order);
CREATE INDEX IX_questions_exam_part ON dbo.questions (exam_id, part, question_number);
CREATE INDEX IX_exam_attempts_exam_status ON dbo.exam_attempts (exam_id, status);
CREATE INDEX IX_attempt_answers_question_correct ON dbo.attempt_answers (question_id, is_correct);
GO

-- View thống kê Top câu hỏi nhiều sinh viên làm sai nhất (phục vụ dashboard Giảng viên)
CREATE VIEW dbo.vw_TopMissedQuestions AS
SELECT
    q.exam_id,
    q.id AS question_id,
    q.question_number,
    q.part,
    q.question_text,
    q.correct_option,
    COUNT(aa.id) AS total_attempts,
    SUM(CASE WHEN aa.is_correct = 0 THEN 1 ELSE 0 END) AS missed_count,
    SUM(CASE WHEN aa.selected_option IS NULL THEN 1 ELSE 0 END) AS skipped_count,
    CAST(
        CASE WHEN COUNT(aa.id) = 0 THEN 0
             ELSE (SUM(CASE WHEN aa.is_correct = 0 THEN 1.0 ELSE 0.0 END) * 100.0) / COUNT(aa.id)
        END AS DECIMAL(5,2)
    ) AS missed_rate_pct
FROM dbo.questions q
LEFT JOIN dbo.attempt_answers aa ON aa.question_id = q.id
LEFT JOIN dbo.exam_attempts ea ON ea.id = aa.attempt_id
    AND ea.status IN (N'submitted', N'auto_submitted')
GROUP BY q.exam_id, q.id, q.question_number, q.part, q.question_text, q.correct_option;
GO

-- Tài khoản giảng viên mặc định (mật khẩu sẽ được tạo qua backend init_db với bcrypt/argon2)
-- Email: admin@toeic.edu.vn | Password: Admin@123
PRINT N'Khởi tạo CSDL TOEIC_2386400042 thành công!';
GO
