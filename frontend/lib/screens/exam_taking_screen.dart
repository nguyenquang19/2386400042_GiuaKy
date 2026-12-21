import 'dart:async';

import 'package:flutter/material.dart';

import '../config/api_config.dart';
import '../models/exam_models.dart';
import '../services/api_service.dart';
import 'exam_result_screen.dart';

class ExamTakingScreen extends StatefulWidget {
  final ExamSession session;

  const ExamTakingScreen({super.key, required this.session});

  @override
  State<ExamTakingScreen> createState() => _ExamTakingScreenState();
}

class _ExamTakingScreenState extends State<ExamTakingScreen> {
  final Map<int, String?> _answers = {}; // question_id -> canonical optionKey (A/B/C/D) or null
  late Map<int, PassageModel> _passageMap;
  int _currentIndex = 0;
  late int _remainingSeconds;
  Timer? _timer;
  bool _warnedLowTime = false;
  bool _isLocked = false;
  bool _isSubmitting = false;

  @override
  void initState() {
    super.initState();
    _passageMap = {for (var p in widget.session.passages) p.id: p};
    _remainingSeconds = widget.session.durationMinutes * 60;
    _startTimer();
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  void _startTimer() {
    _timer = Timer.periodic(const Duration(seconds: 1), (t) {
      if (!mounted) return;
      if (_remainingSeconds <= 1) {
        t.cancel();
        setState(() {
          _remainingSeconds = 0;
          _isLocked = true; // Lock answers immediately when timer expires
        });
        _submitNow(autoSubmitted: true);
        return;
      }
      setState(() {
        _remainingSeconds--;
      });
      // Warning when <= 5 minutes left
      if (_remainingSeconds <= 300 && !_warnedLowTime) {
        _warnedLowTime = true;
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            backgroundColor: Color(AppColors.danger),
            duration: Duration(seconds: 4),
            content: Text('Cảnh báo: Chỉ còn 5 phút làm bài! Hệ thống sẽ tự động thu bài khi hết giờ.'),
          ),
        );
      }
    });
  }

  String _formatTime(int totalSec) {
    final m = totalSec ~/ 60;
    final s = totalSec % 60;
    return '${m.toString().padLeft(2, '0')}:${s.toString().padLeft(2, '0')}';
  }

  int get _answeredCount =>
      _answers.values.where((v) => v != null && v.isNotEmpty).length;

  int get _unansweredCount => widget.session.questions.length - _answeredCount;

  void _toggleOption(int questionId, String canonicalKey) {
    if (_isLocked || _isSubmitting) return;
    setState(() {
      // Allow changing OR cancelling (deselecting) the current selection
      if (_answers[questionId] == canonicalKey) {
        _answers[questionId] = null;
      } else {
        _answers[questionId] = canonicalKey;
      }
    });
    ApiService.saveDraftAnswers(
      attemptId: widget.session.attemptId,
      answers: {questionId: _answers[questionId]},
    );
  }

  Future<void> _confirmSubmit() async {
    if (_isSubmitting) return;
    final unanswered = _unansweredCount;
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(18)),
        title: Row(
          children: [
            Icon(
              unanswered > 0 ? Icons.warning_amber_rounded : Icons.check_circle_outline,
              color: Color(unanswered > 0 ? AppColors.warning : AppColors.success),
            ),
            SizedBox(width: 8),
            Text('Xác nhận nộp bài', style: TextStyle(fontSize: 18)),
          ],
        ),
        content: Text(
          unanswered > 0
              ? 'Bạn còn $unanswered câu chưa hoàn thành!\n\nĐã trả lời: $_answeredCount câu · Chưa làm: $unanswered câu.\nSau khi nộp bài bạn không thể thay đổi đáp án. Bạn chắc chắn muốn nộp bài ngay?'
              : 'Bạn đã hoàn thành toàn bộ ${widget.session.questions.length} câu hỏi.\nSau khi nộp bài không thể chỉnh sửa. Xác nhận nộp bài?',
          style: TextStyle(fontSize: 14, color: Color(AppColors.muted)),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx, false),
            child: Text('Tiếp tục làm'),
          ),
          ElevatedButton(
            style: ElevatedButton.styleFrom(
              backgroundColor: Color(AppColors.primary),
              foregroundColor: Colors.white,
            ),
            onPressed: () => Navigator.pop(ctx, true),
            child: Text('Nộp bài ngay'),
          ),
        ],
      ),
    );
    if (confirmed == true) {
      await _submitNow(autoSubmitted: false);
    }
  }

  Future<void> _submitNow({required bool autoSubmitted}) async {
    if (_isSubmitting) return;
    _timer?.cancel();
    setState(() {
      _isSubmitting = true;
      _isLocked = true;
    });

    try {
      final result = await ApiService.submitExam(
        attemptId: widget.session.attemptId,
        answers: _answers,
        autoSubmitted: autoSubmitted,
      );
      if (!mounted) return;
      Navigator.pushReplacement(
        context,
        MaterialPageRoute(builder: (_) => ExamResultScreen(result: result)),
      );
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _isSubmitting = false;
        _isLocked = autoSubmitted;
      });
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          backgroundColor: Color(AppColors.danger),
          content: Text('Lỗi nộp bài: ${e.toString().replaceFirst("Exception: ", "")}'),
        ),
      );
    }
  }

  void _openQuestionGrid() {
    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
      ),
      builder: (ctx) => DraggableScrollableSheet(
        initialChildSize: 0.65,
        minChildSize: 0.4,
        maxChildSize: 0.9,
        expand: false,
        builder: (_, scrollCtrl) => Padding(
          padding: EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Text(
                    'Bảng câu hỏi (Đã làm $_answeredCount/${widget.session.questions.length})',
                    style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
                  ),
                  IconButton(
                    icon: Icon(Icons.close),
                    onPressed: () => Navigator.pop(ctx),
                  ),
                ],
              ),
              SizedBox(height: 8),
              Wrap(
                spacing: 8,
                children: [5, 6, 7].map((part) {
                  final idx = widget.session.questions.indexWhere((q) => q.part == part);
                  if (idx == -1) return SizedBox.shrink();
                  return ActionChip(
                    label: Text('Part $part'),
                    onPressed: () {
                      setState(() => _currentIndex = idx);
                      Navigator.pop(ctx);
                    },
                  );
                }).toList(),
              ),
              SizedBox(height: 12),
              Expanded(
                child: GridView.builder(
                  controller: scrollCtrl,
                  gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
                    crossAxisCount: 6,
                    crossAxisSpacing: 8,
                    mainAxisSpacing: 8,
                    childAspectRatio: 1.25,
                  ),
                  itemCount: widget.session.questions.length,
                  itemBuilder: (_, i) {
                    final q = widget.session.questions[i];
                    final answered = _answers[q.id] != null;
                    final isCurrent = i == _currentIndex;
                    return InkWell(
                      onTap: () {
                        setState(() => _currentIndex = i);
                        Navigator.pop(ctx);
                      },
                      borderRadius: BorderRadius.circular(8),
                      child: Container(
                        alignment: Alignment.center,
                        decoration: BoxDecoration(
                          color: isCurrent
                              ? Color(AppColors.primary)
                              : (answered ? Color(AppColors.primarySoft) : Color(AppColors.surface)),
                          borderRadius: BorderRadius.circular(8),
                          border: Border.all(
                            color: isCurrent || answered
                                ? Color(AppColors.primary)
                                : Color(AppColors.border),
                          ),
                        ),
                        child: Text(
                          '${q.questionNumber}',
                          style: TextStyle(
                            fontSize: 12,
                            fontWeight: FontWeight.w600,
                            color: isCurrent
                                ? Colors.white
                                : (answered ? Color(AppColors.primary) : Color(AppColors.muted)),
                          ),
                        ),
                      ),
                    );
                  },
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final q = widget.session.questions[_currentIndex];
    final passage = q.passageId != null ? _passageMap[q.passageId!] : null;
    final isLowTime = _remainingSeconds <= 300;
    final progress = (_answeredCount / widget.session.questions.length).clamp(0.0, 1.0);

    return Scaffold(
      backgroundColor: Color(AppColors.bg),
      appBar: AppBar(
        backgroundColor: Color(AppColors.surface),
        elevation: 0,
        leadingWidth: 74,
        leading: TextButton(
          onPressed: () async {
            final exit = await showDialog<bool>(
              context: context,
              builder: (ctx) => AlertDialog(
                title: Text('Thoát bài thi?'),
                content: Text('Tiến trình tạm thời đã được lưu. Bạn muốn quay lại danh sách đề?'),
                actions: [
                  TextButton(onPressed: () => Navigator.pop(ctx, false), child: Text('Ở lại')),
                  TextButton(onPressed: () => Navigator.pop(ctx, true), child: Text('Thoát')),
                ],
              ),
            );
            if (exit == true && context.mounted) Navigator.pop(context);
          },
          child: Text('← Thoát', style: TextStyle(color: Color(AppColors.muted), fontSize: 13)),
        ),
        centerTitle: true,
        title: Container(
          padding: EdgeInsets.symmetric(horizontal: 12, vertical: 6),
          decoration: BoxDecoration(
            color: Color(isLowTime ? AppColors.dangerSoft : AppColors.primarySoft),
            borderRadius: BorderRadius.circular(999),
          ),
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              Icon(
                Icons.timer_outlined,
                size: 16,
                color: Color(isLowTime ? AppColors.danger : AppColors.primary),
              ),
              SizedBox(width: 5),
              Text(
                _formatTime(_remainingSeconds),
                style: TextStyle(
                  fontSize: 14,
                  fontWeight: FontWeight.bold,
                  color: Color(isLowTime ? AppColors.danger : AppColors.primary),
                ),
              ),
            ],
          ),
        ),
        actions: [
          Padding(
            padding: EdgeInsets.only(right: 12),
            child: ElevatedButton(
              style: ElevatedButton.styleFrom(
                backgroundColor: Color(AppColors.primary),
                foregroundColor: Colors.white,
                padding: EdgeInsets.symmetric(horizontal: 12),
                minimumSize: Size(0, 34),
                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
              ),
              onPressed: _isSubmitting ? null : _confirmSubmit,
              child: Text('Nộp bài', style: TextStyle(fontSize: 12, fontWeight: FontWeight.w600)),
            ),
          ),
        ],
      ),
      body: Column(
        children: [
          // Progress bar
          Container(
            color: Color(AppColors.surface),
            padding: EdgeInsets.fromLTRB(16, 4, 16, 10),
            child: Column(
              children: [
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    Text(
                      'Câu ${_currentIndex + 1} / ${widget.session.questions.length} · Part ${q.part}',
                      style: TextStyle(fontSize: 12, fontWeight: FontWeight.w600, color: Color(AppColors.muted)),
                    ),
                    Text(
                      'Đã làm: $_answeredCount/${widget.session.questions.length}',
                      style: TextStyle(fontSize: 12, fontWeight: FontWeight.w600, color: Color(AppColors.primary)),
                    ),
                  ],
                ),
                SizedBox(height: 6),
                ClipRRect(
                  borderRadius: BorderRadius.circular(4),
                  child: LinearProgressIndicator(
                    value: progress,
                    minHeight: 6,
                    backgroundColor: Color(AppColors.border),
                    valueColor: AlwaysStoppedAnimation(Color(AppColors.primary)),
                  ),
                ),
              ],
            ),
          ),
          // Warning banner when <= 5 min left
          if (isLowTime)
            Container(
              width: double.infinity,
              color: Color(AppColors.dangerSoft),
              padding: EdgeInsets.symmetric(horizontal: 16, vertical: 8),
              child: Text(
                '⚠ Sắp hết giờ! Hệ thống sẽ tự động thu bài và khóa đáp án khi về 00:00.',
                style: TextStyle(
                  color: Color(AppColors.danger),
                  fontSize: 12,
                  fontWeight: FontWeight.w600,
                ),
              ),
            ),
          // Question + Passage body
          Expanded(
            child: SingleChildScrollView(
              padding: EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  // Part 6 & Part 7 Passage Card
                  if (passage != null) ...[
                    Container(
                      width: double.infinity,
                      padding: EdgeInsets.all(14),
                      decoration: BoxDecoration(
                        color: Color(AppColors.surface),
                        borderRadius: BorderRadius.circular(14),
                        border: Border.all(color: Color(AppColors.border)),
                      ),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Container(
                            padding: EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                            decoration: BoxDecoration(
                              color: Color(AppColors.warningSoft),
                              borderRadius: BorderRadius.circular(999),
                            ),
                            child: Text(
                              'PART ${passage.part} · ${passage.title}',
                              style: TextStyle(
                                color: Color(AppColors.warning),
                                fontSize: 11,
                                fontWeight: FontWeight.w600,
                              ),
                            ),
                          ),
                          SizedBox(height: 10),
                          Text(
                            passage.content,
                            style: TextStyle(fontSize: 13.5, height: 1.55, color: Color(AppColors.text)),
                          ),
                        ],
                      ),
                    ),
                    SizedBox(height: 12),
                  ],
                  // Question Stem Card
                  Container(
                    width: double.infinity,
                    padding: EdgeInsets.all(16),
                    decoration: BoxDecoration(
                      color: Color(AppColors.surface),
                      borderRadius: BorderRadius.circular(16),
                      border: Border.all(color: Color(AppColors.border)),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Container(
                          padding: EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                          decoration: BoxDecoration(
                            color: Color(AppColors.primarySoft),
                            borderRadius: BorderRadius.circular(999),
                          ),
                          child: Text(
                            'PART ${q.part} · Câu ${q.questionNumber}',
                            style: TextStyle(
                              color: Color(AppColors.primary),
                              fontSize: 11,
                              fontWeight: FontWeight.w600,
                            ),
                          ),
                        ),
                        SizedBox(height: 10),
                        Text(
                          q.questionText,
                          style: TextStyle(
                            fontSize: 15,
                            fontWeight: FontWeight.w600,
                            height: 1.4,
                            color: Color(AppColors.text),
                          ),
                        ),
                      ],
                    ),
                  ),
                  SizedBox(height: 14),
                  // 4 Options (tap to select, tap again to cancel/deselect)
                  ...q.choices.map((ch) {
                    final selected = _answers[q.id] == ch.optionKey;
                    return Container(
                      margin: EdgeInsets.only(bottom: 10),
                      child: InkWell(
                        onTap: () => _toggleOption(q.id, ch.optionKey),
                        borderRadius: BorderRadius.circular(12),
                        child: Container(
                          padding: EdgeInsets.symmetric(horizontal: 14, vertical: 13),
                          decoration: BoxDecoration(
                            color: Color(selected ? AppColors.primarySoft : AppColors.surface),
                            borderRadius: BorderRadius.circular(12),
                            border: Border.all(
                              color: Color(selected ? AppColors.primary : AppColors.border),
                              width: selected ? 1.6 : 1.0,
                            ),
                          ),
                          child: Row(
                            children: [
                              Container(
                                width: 28,
                                height: 28,
                                alignment: Alignment.center,
                                decoration: BoxDecoration(
                                  shape: BoxShape.circle,
                                  color: Color(selected ? AppColors.primary : AppColors.bg),
                                ),
                                child: Text(
                                  ch.displayLabel,
                                  style: TextStyle(
                                    fontSize: 12,
                                    fontWeight: FontWeight.bold,
                                    color: selected ? Colors.white : Color(AppColors.muted),
                                  ),
                                ),
                              ),
                              SizedBox(width: 12),
                              Expanded(
                                child: Text(
                                  ch.optionText,
                                  style: TextStyle(
                                    fontSize: 14,
                                    fontWeight: selected ? FontWeight.w600 : FontWeight.w500,
                                    color: Color(selected ? AppColors.primary : AppColors.text),
                                  ),
                                ),
                              ),
                            ],
                          ),
                        ),
                      ),
                    );
                  }),
                  SizedBox(height: 6),
                  Text(
                    '💡 Chạm lại vào đáp án đang chọn để hủy lựa chọn.',
                    style: TextStyle(fontSize: 12, color: Color(AppColors.muted)),
                  ),
                ],
              ),
            ),
          ),
          // Bottom navigation bar
          Container(
            padding: EdgeInsets.fromLTRB(16, 10, 16, 20),
            decoration: BoxDecoration(
              color: Color(AppColors.surface),
              border: Border(top: BorderSide(color: Color(AppColors.border))),
            ),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                OutlinedButton(
                  onPressed: _currentIndex > 0 ? () => setState(() => _currentIndex--) : null,
                  child: Text('← Trước'),
                ),
                TextButton(
                  style: TextButton.styleFrom(
                    backgroundColor: Color(AppColors.primarySoft),
                    foregroundColor: Color(AppColors.primary),
                    padding: EdgeInsets.symmetric(horizontal: 14, vertical: 10),
                  ),
                  onPressed: _openQuestionGrid,
                  child: Text('Bảng câu ($_answeredCount/${widget.session.questions.length})'),
                ),
                ElevatedButton(
                  style: ElevatedButton.styleFrom(
                    backgroundColor: Color(AppColors.primary),
                    foregroundColor: Colors.white,
                  ),
                  onPressed: _currentIndex < widget.session.questions.length - 1
                      ? () => setState(() => _currentIndex++)
                      : _confirmSubmit,
                  child: Text(
                    _currentIndex < widget.session.questions.length - 1 ? 'Tiếp →' : 'Nộp bài',
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
