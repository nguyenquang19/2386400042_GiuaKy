import 'package:flutter/material.dart';

import '../config/api_config.dart';
import '../models/exam_models.dart';

class ExamResultScreen extends StatefulWidget {
  final ExamResultModel result;

  const ExamResultScreen({super.key, required this.result});

  @override
  State<ExamResultScreen> createState() => _ExamResultScreenState();
}

class _ExamResultScreenState extends State<ExamResultScreen> {
  String _filter = 'all'; // all | wrong | skipped | correct

  Widget _metricCard(String label, int value, Color fg, Color bg) {
    return Expanded(
      child: Container(
        padding: EdgeInsets.symmetric(vertical: 14),
        decoration: BoxDecoration(
          color: bg,
          borderRadius: BorderRadius.circular(12),
        ),
        child: Column(
          children: [
            Text(
              '$value',
              style: TextStyle(fontSize: 22, fontWeight: FontWeight.bold, color: fg),
            ),
            SizedBox(height: 2),
            Text(
              label,
              style: TextStyle(fontSize: 12, fontWeight: FontWeight.w600, color: fg),
            ),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final r = widget.result;
    final filtered = _filter == 'all'
        ? r.reviews
        : r.reviews.where((item) => item.status == _filter).toList();

    return Scaffold(
      backgroundColor: Color(AppColors.bg),
      body: Column(
        children: [
          // Score Hero Banner (matches Figma Mobile Screen 05)
          Container(
            width: double.infinity,
            padding: EdgeInsets.fromLTRB(20, 52, 20, 24),
            color: Color(AppColors.primary),
            child: Column(
              children: [
                Text(
                  r.status == 'auto_submitted'
                      ? 'HẾT GIỜ · HỆ THỐNG TỰ ĐỘNG THU BÀI'
                      : 'KẾT QUẢ BÀI THI',
                  style: TextStyle(
                    color: Color(0xFFBFDBFE),
                    fontSize: 12,
                    fontWeight: FontWeight.w600,
                    letterSpacing: 0.5,
                  ),
                ),
                SizedBox(height: 6),
                Text(
                  '${r.score.toStringAsFixed(0)} / 100',
                  style: TextStyle(
                    color: Colors.white,
                    fontSize: 42,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                SizedBox(height: 4),
                Text(
                  'Ước tính TOEIC Reading: ~${r.estimatedToeic} / 495',
                  style: TextStyle(color: Color(0xFFDBEAFE), fontSize: 13),
                ),
                SizedBox(height: 2),
                Text(
                  '${r.studentName} · ${r.studentCode}',
                  style: TextStyle(color: Color(0xFFBFDBFE), fontSize: 12),
                ),
              ],
            ),
          ),
          Expanded(
            child: ListView(
              padding: EdgeInsets.all(16),
              children: [
                // 3 Metric Cards: Đúng / Sai / Bỏ qua
                Row(
                  children: [
                    _metricCard(
                      'Câu đúng',
                      r.correctCount,
                      Color(AppColors.success),
                      Color(AppColors.successSoft),
                    ),
                    SizedBox(width: 10),
                    _metricCard(
                      'Câu sai',
                      r.wrongCount,
                      Color(AppColors.danger),
                      Color(AppColors.dangerSoft),
                    ),
                    SizedBox(width: 10),
                    _metricCard(
                      'Bỏ qua',
                      r.skippedCount,
                      Color(AppColors.warning),
                      Color(AppColors.warningSoft),
                    ),
                  ],
                ),
                SizedBox(height: 16),
                // Part Breakdown
                Container(
                  padding: EdgeInsets.all(14),
                  decoration: BoxDecoration(
                    color: Color(AppColors.surface),
                    borderRadius: BorderRadius.circular(14),
                    border: Border.all(color: Color(AppColors.border)),
                  ),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text('Phân tích theo Part', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 14)),
                      SizedBox(height: 10),
                      ...r.partResults.map((p) {
                        final ratio = p.total > 0 ? p.correct / p.total : 0.0;
                        return Padding(
                          padding: EdgeInsets.only(bottom: 8),
                          child: Row(
                            children: [
                              SizedBox(
                                width: 58,
                                child: Text('Part ${p.part}', style: TextStyle(fontWeight: FontWeight.w600, fontSize: 13)),
                              ),
                              Expanded(
                                child: ClipRRect(
                                  borderRadius: BorderRadius.circular(4),
                                  child: LinearProgressIndicator(
                                    value: ratio,
                                    minHeight: 8,
                                    backgroundColor: Color(AppColors.border),
                                    valueColor: AlwaysStoppedAnimation(Color(AppColors.primary)),
                                  ),
                                ),
                              ),
                              SizedBox(width: 10),
                              Text('${p.correct}/${p.total} đúng', style: TextStyle(fontSize: 12, color: Color(AppColors.muted))),
                            ],
                          ),
                        );
                      }),
                    ],
                  ),
                ),
                SizedBox(height: 16),
                Text(
                  'Chi tiết & Gợi ý đáp án',
                  style: TextStyle(fontSize: 15, fontWeight: FontWeight.bold),
                ),
                SizedBox(height: 8),
                SingleChildScrollView(
                  scrollDirection: Axis.horizontal,
                  child: Row(
                    children: [
                      ['all', 'Tất cả (${r.reviews.length})'],
                      ['wrong', 'Sai (${r.wrongCount})'],
                      ['skipped', 'Bỏ qua (${r.skippedCount})'],
                      ['correct', 'Đúng (${r.correctCount})'],
                    ].map((pair) {
                      final active = _filter == pair[0];
                      return Padding(
                        padding: EdgeInsets.only(right: 8),
                        child: ChoiceChip(
                          label: Text(pair[1]),
                          selected: active,
                          onSelected: (_) => setState(() => _filter = pair[0]),
                        ),
                      );
                    }).toList(),
                  ),
                ),
                SizedBox(height: 10),
                ...filtered.map((item) {
                  final isOk = item.status == 'correct';
                  final isSkip = item.status == 'skipped';
                  final fg = Color(isOk
                      ? AppColors.success
                      : (isSkip ? AppColors.warning : AppColors.danger));
                  final bg = Color(isOk
                      ? AppColors.successSoft
                      : (isSkip ? AppColors.warningSoft : AppColors.dangerSoft));
                  final label = isOk ? 'ĐÚNG' : (isSkip ? 'BỎ QUA' : 'SAI');

                  return Container(
                    margin: EdgeInsets.only(bottom: 12),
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
                          decoration: BoxDecoration(color: bg, borderRadius: BorderRadius.circular(999)),
                          child: Text(
                            'Câu ${item.questionNumber} · Part ${item.part} · $label',
                            style: TextStyle(color: fg, fontSize: 11, fontWeight: FontWeight.w600),
                          ),
                        ),
                        SizedBox(height: 8),
                        Text(
                          item.questionText,
                          style: TextStyle(fontSize: 13.5, fontWeight: FontWeight.w600),
                        ),
                        SizedBox(height: 6),
                        Text(
                          'Bạn chọn: ${item.selectedOption ?? "Chưa chọn"}   ·   Đáp án đúng: ${item.correctOption}',
                          style: TextStyle(fontSize: 12.5, fontWeight: FontWeight.w600, color: fg),
                        ),
                        if (item.hint.isNotEmpty) ...[
                          SizedBox(height: 8),
                          Container(
                            width: double.infinity,
                            padding: EdgeInsets.all(10),
                            decoration: BoxDecoration(
                              color: Color(AppColors.primarySoft),
                              borderRadius: BorderRadius.circular(8),
                            ),
                            child: Text(
                              '💡 Gợi ý: ${item.hint}',
                              style: TextStyle(fontSize: 12.5, color: Color(AppColors.primary)),
                            ),
                          ),
                        ],
                      ],
                    ),
                  );
                }),
              ],
            ),
          ),
          Container(
            padding: EdgeInsets.fromLTRB(16, 10, 16, 20),
            color: Color(AppColors.surface),
            child: SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                style: ElevatedButton.styleFrom(
                  backgroundColor: Color(AppColors.primary),
                  foregroundColor: Colors.white,
                  padding: EdgeInsets.symmetric(vertical: 13),
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                ),
                onPressed: () => Navigator.popUntil(context, (route) => route.isFirst),
                child: Text('Về danh sách đề thi', style: TextStyle(fontSize: 14, fontWeight: FontWeight.w600)),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
