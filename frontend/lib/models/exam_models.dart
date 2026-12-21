class PublishedExam {
  final int id;
  final String title;
  final String? description;
  final int durationMinutes;
  final int totalQuestions;

  PublishedExam({
    required this.id,
    required this.title,
    this.description,
    required this.durationMinutes,
    required this.totalQuestions,
  });

  factory PublishedExam.fromJson(Map<String, dynamic> json) {
    return PublishedExam(
      id: json['id'] as int,
      title: json['title'] as String,
      description: json['description'] as String?,
      durationMinutes: json['duration_minutes'] as int,
      totalQuestions: json['total_questions'] as int,
    );
  }
}

class PassageModel {
  final int id;
  final int part;
  final int passageOrder;
  final String title;
  final String content;

  PassageModel({
    required this.id,
    required this.part,
    required this.passageOrder,
    required this.title,
    required this.content,
  });

  factory PassageModel.fromJson(Map<String, dynamic> json) {
    return PassageModel(
      id: json['id'] as int,
      part: json['part'] as int,
      passageOrder: json['passage_order'] as int,
      title: json['title'] as String,
      content: json['content'] as String,
    );
  }
}

class StudentChoiceModel {
  final String optionKey; // canonical key A/B/C/D sent to server
  final String displayLabel; // label shown (A/B/C/D)
  final String optionText;

  StudentChoiceModel({
    required this.optionKey,
    required this.displayLabel,
    required this.optionText,
  });

  factory StudentChoiceModel.fromJson(Map<String, dynamic> json) {
    return StudentChoiceModel(
      optionKey: json['option_key'] as String,
      displayLabel: json['display_label'] as String,
      optionText: json['option_text'] as String,
    );
  }
}

class StudentQuestionModel {
  final int id;
  final int? passageId;
  final int part;
  final int questionNumber;
  final int displayOrder;
  final String questionText;
  final List<StudentChoiceModel> choices;

  StudentQuestionModel({
    required this.id,
    this.passageId,
    required this.part,
    required this.questionNumber,
    required this.displayOrder,
    required this.questionText,
    required this.choices,
  });

  factory StudentQuestionModel.fromJson(Map<String, dynamic> json) {
    return StudentQuestionModel(
      id: json['id'] as int,
      passageId: json['passage_id'] as int?,
      part: json['part'] as int,
      questionNumber: json['question_number'] as int,
      displayOrder: json['display_order'] as int,
      questionText: json['question_text'] as String,
      choices: (json['choices'] as List<dynamic>)
          .map((e) => StudentChoiceModel.fromJson(e as Map<String, dynamic>))
          .toList(),
    );
  }
}

class ExamSession {
  final int attemptId;
  final int examId;
  final String examTitle;
  final String studentCode;
  final String studentName;
  final int durationMinutes;
  final int totalQuestions;
  final DateTime startedAt;
  final DateTime expiresAt;
  final List<PassageModel> passages;
  final List<StudentQuestionModel> questions;

  ExamSession({
    required this.attemptId,
    required this.examId,
    required this.examTitle,
    required this.studentCode,
    required this.studentName,
    required this.durationMinutes,
    required this.totalQuestions,
    required this.startedAt,
    required this.expiresAt,
    required this.passages,
    required this.questions,
  });

  factory ExamSession.fromJson(Map<String, dynamic> json) {
    return ExamSession(
      attemptId: json['attempt_id'] as int,
      examId: json['exam_id'] as int,
      examTitle: json['exam_title'] as String,
      studentCode: json['student_code'] as String,
      studentName: json['student_name'] as String,
      durationMinutes: json['duration_minutes'] as int,
      totalQuestions: json['total_questions'] as int,
      startedAt: DateTime.parse(json['started_at'] as String),
      expiresAt: DateTime.parse(json['expires_at'] as String),
      passages: (json['passages'] as List<dynamic>)
          .map((e) => PassageModel.fromJson(e as Map<String, dynamic>))
          .toList(),
      questions: (json['questions'] as List<dynamic>)
          .map((e) => StudentQuestionModel.fromJson(e as Map<String, dynamic>))
          .toList(),
    );
  }
}

class PartResultModel {
  final int part;
  final int correct;
  final int wrong;
  final int skipped;
  final int total;

  PartResultModel({
    required this.part,
    required this.correct,
    required this.wrong,
    required this.skipped,
    required this.total,
  });

  factory PartResultModel.fromJson(Map<String, dynamic> json) {
    return PartResultModel(
      part: json['part'] as int,
      correct: json['correct'] as int,
      wrong: json['wrong'] as int,
      skipped: json['skipped'] as int,
      total: json['total'] as int,
    );
  }
}

class ChoiceReviewModel {
  final String optionKey;
  final String optionText;

  ChoiceReviewModel({required this.optionKey, required this.optionText});

  factory ChoiceReviewModel.fromJson(Map<String, dynamic> json) {
    return ChoiceReviewModel(
      optionKey: json['option_key'] as String,
      optionText: json['option_text'] as String,
    );
  }
}

class QuestionReviewModel {
  final int questionId;
  final int questionNumber;
  final int part;
  final String questionText;
  final List<ChoiceReviewModel> choices;
  final String? selectedOption;
  final String correctOption;
  final String status; // correct | wrong | skipped
  final String hint;

  QuestionReviewModel({
    required this.questionId,
    required this.questionNumber,
    required this.part,
    required this.questionText,
    required this.choices,
    this.selectedOption,
    required this.correctOption,
    required this.status,
    required this.hint,
  });

  factory QuestionReviewModel.fromJson(Map<String, dynamic> json) {
    return QuestionReviewModel(
      questionId: json['question_id'] as int,
      questionNumber: json['question_number'] as int,
      part: json['part'] as int,
      questionText: json['question_text'] as String,
      choices: (json['choices'] as List<dynamic>)
          .map((e) => ChoiceReviewModel.fromJson(e as Map<String, dynamic>))
          .toList(),
      selectedOption: json['selected_option'] as String?,
      correctOption: json['correct_option'] as String,
      status: json['status'] as String,
      hint: json['hint'] as String,
    );
  }
}

class ExamResultModel {
  final int attemptId;
  final int examId;
  final String examTitle;
  final String studentCode;
  final String studentName;
  final String status;
  final int totalQuestions;
  final int correctCount;
  final int wrongCount;
  final int skippedCount;
  final double score;
  final int estimatedToeic;
  final List<PartResultModel> partResults;
  final List<QuestionReviewModel> reviews;

  ExamResultModel({
    required this.attemptId,
    required this.examId,
    required this.examTitle,
    required this.studentCode,
    required this.studentName,
    required this.status,
    required this.totalQuestions,
    required this.correctCount,
    required this.wrongCount,
    required this.skippedCount,
    required this.score,
    required this.estimatedToeic,
    required this.partResults,
    required this.reviews,
  });

  factory ExamResultModel.fromJson(Map<String, dynamic> json) {
    return ExamResultModel(
      attemptId: json['attempt_id'] as int,
      examId: json['exam_id'] as int,
      examTitle: json['exam_title'] as String,
      studentCode: json['student_code'] as String,
      studentName: json['student_name'] as String,
      status: json['status'] as String,
      totalQuestions: json['total_questions'] as int,
      correctCount: json['correct_count'] as int,
      wrongCount: json['wrong_count'] as int,
      skippedCount: json['skipped_count'] as int,
      score: (json['score'] as num).toDouble(),
      estimatedToeic: json['estimated_toeic'] as int,
      partResults: (json['part_results'] as List<dynamic>)
          .map((e) => PartResultModel.fromJson(e as Map<String, dynamic>))
          .toList(),
      reviews: (json['reviews'] as List<dynamic>)
          .map((e) => QuestionReviewModel.fromJson(e as Map<String, dynamic>))
          .toList(),
    );
  }
}
