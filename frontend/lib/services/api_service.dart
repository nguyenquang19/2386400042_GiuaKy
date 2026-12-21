import 'dart:convert';

import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

import '../config/api_config.dart';
import '../models/exam_models.dart';

class ApiService {
  static Future<List<PublishedExam>> fetchPublishedExams() async {
    final baseUrl = await ApiConfig.getBaseUrl();
    final res = await http
        .get(Uri.parse('$baseUrl/student/exams'))
        .timeout(const Duration(seconds: 12));
    if (res.statusCode != 200) {
      throw Exception('Không thể tải danh sách đề thi (${res.statusCode}).');
    }
    final List<dynamic> data = jsonDecode(utf8.decode(res.bodyBytes));
    return data
        .map((e) => PublishedExam.fromJson(e as Map<String, dynamic>))
        .toList();
  }

  static Future<ExamSession> startExam({
    required int examId,
    required String studentCode,
    required String studentName,
  }) async {
    final baseUrl = await ApiConfig.getBaseUrl();
    final res = await http
        .post(
          Uri.parse('$baseUrl/student/exams/$examId/start'),
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode({
            'student_code': studentCode,
            'student_name': studentName,
          }),
        )
        .timeout(const Duration(seconds: 15));

    if (res.statusCode != 200) {
      final body = jsonDecode(utf8.decode(res.bodyBytes));
      throw Exception(body['detail'] ?? 'Không thể bắt đầu bài thi.');
    }
    final data = jsonDecode(utf8.decode(res.bodyBytes)) as Map<String, dynamic>;
    return ExamSession.fromJson(data);
  }

  static Future<void> saveDraftAnswers({
    required int attemptId,
    required Map<int, String?> answers,
  }) async {
    // Persist locally first so temporary choices survive rebuilds
    final prefs = await SharedPreferences.getInstance();
    final encoded = answers.map((k, v) => MapEntry(k.toString(), v));
    await prefs.setString('draft_attempt_$attemptId', jsonEncode(encoded));

    // Sync to backend silently (non-blocking)
    try {
      final baseUrl = await ApiConfig.getBaseUrl();
      final payload = {
        'answers': answers.entries
            .map((e) => {'question_id': e.key, 'selected_option': e.value})
            .toList(),
      };
      await http
          .put(
            Uri.parse('$baseUrl/student/attempts/$attemptId/answers'),
            headers: {'Content-Type': 'application/json'},
            body: jsonEncode(payload),
          )
          .timeout(const Duration(seconds: 8));
    } catch (_) {
      // Keep local draft safely even if network blips
    }
  }

  static Future<void> clearLocalDraft(int attemptId) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('draft_attempt_$attemptId');
  }

  static Future<ExamResultModel> submitExam({
    required int attemptId,
    required Map<int, String?> answers,
    bool autoSubmitted = false,
  }) async {
    final baseUrl = await ApiConfig.getBaseUrl();
    final strMap = answers.map((k, v) => MapEntry(k.toString(), v));
    final res = await http
        .post(
          Uri.parse('$baseUrl/student/attempts/$attemptId/submit'),
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode({
            'answers': strMap,
            'auto_submitted': autoSubmitted,
          }),
        )
        .timeout(const Duration(seconds: 20));

    if (res.statusCode != 200) {
      final body = jsonDecode(utf8.decode(res.bodyBytes));
      throw Exception(body['detail'] ?? 'Nộp bài thất bại.');
    }
    await clearLocalDraft(attemptId);
    final data = jsonDecode(utf8.decode(res.bodyBytes)) as Map<String, dynamic>;
    return ExamResultModel.fromJson(data);
  }
}
