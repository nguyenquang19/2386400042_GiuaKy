import 'package:flutter/material.dart';

import '../config/api_config.dart';
import '../models/exam_models.dart';
import '../services/api_service.dart';
import 'exam_taking_screen.dart';

class ExamListScreen extends StatefulWidget {
  const ExamListScreen({super.key});

  @override
  State<ExamListScreen> createState() => _ExamListScreenState();
}

class _ExamListScreenState extends State<ExamListScreen> {
  final _codeCtrl = TextEditingController(text: '2386400042');
  final _nameCtrl = TextEditingController(text: 'Nguyễn Phan Quang');
  List<PublishedExam> _exams = [];
  bool _loading = true;
  String? _error;

  @override
  void initState() {
    super.initState();
    _loadExams();
  }

  Future<void> _loadExams() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final list = await ApiService.fetchPublishedExams();
      if (!mounted) return;
      setState(() {
        _exams = list;
        _loading = false;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _error = e.toString().replaceFirst('Exception: ', '');
        _loading = false;
      });
    }
  }

  Future<void> _startExam(PublishedExam exam) async {
    final code = _codeCtrl.text.trim();
    final name = _nameCtrl.text.trim();
    if (code.isEmpty || name.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Vui lòng nhập đầy đủ MSSV và Họ tên!')),
      );
      return;
    }

    showDialog(
      context: context,
      barrierDismissible: false,
      builder: (_) => Center(child: CircularProgressIndicator()),
    );

    try {
      final session = await ApiService.startExam(
        examId: exam.id,
        studentCode: code,
        studentName: name,
      );
      if (!mounted) return;
      Navigator.pop(context); // close loader
      Navigator.push(
        context,
        MaterialPageRoute(
          builder: (_) => ExamTakingScreen(session: session),
        ),
      );
    } catch (e) {
      if (!mounted) return;
      Navigator.pop(context);
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          backgroundColor: Color(AppColors.danger),
          content: Text(e.toString().replaceFirst('Exception: ', '')),
        ),
      );
    }
  }

  Future<void> _openServerSettings() async {
    final current = await ApiConfig.getBaseUrl();
    final ctrl = TextEditingController(text: current);
    if (!mounted) return;
    await showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text('Cấu hình địa chỉ Server API'),
        content: TextField(
          controller: ctrl,
          decoration: InputDecoration(
            labelText: 'API Base URL',
            hintText: 'http://10.0.2.2:8000/api/v1',
            helperText: 'Android Emulator dùng 10.0.2.2:8000',
            border: OutlineInputBorder(),
          ),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx), child: Text('Hủy')),
          ElevatedButton(
            onPressed: () async {
              await ApiConfig.setBaseUrl(ctrl.text);
              if (!ctx.mounted) return;
              Navigator.pop(ctx);
              _loadExams();
            },
            child: Text('Lưu'),
          ),
        ],
      ),
    );
  }

  Widget _badge(String text, Color fg, Color bg, IconData icon) {
    return Container(
      padding: EdgeInsets.symmetric(horizontal: 10, vertical: 5),
      decoration: BoxDecoration(
        color: bg,
        borderRadius: BorderRadius.circular(999),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 14, color: fg),
          SizedBox(width: 4),
          Text(
            text,
            style: TextStyle(color: fg, fontSize: 12, fontWeight: FontWeight.w600),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Color(AppColors.bg),
      body: Column(
        children: [
          // Header banner matching Figma Mobile Screen 01
          Container(
            width: double.infinity,
            padding: EdgeInsets.fromLTRB(20, 50, 16, 20),
            color: Color(AppColors.primary),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'TOEIC Reading App',
                      style: TextStyle(
                        color: Colors.white,
                        fontSize: 22,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                    SizedBox(height: 4),
                    Text(
                      'Sinh viên: ${_nameCtrl.text} · ${_codeCtrl.text}',
                      style: TextStyle(color: Color(0xFFDBEAFE), fontSize: 12),
                    ),
                  ],
                ),
                IconButton(
                  onPressed: _openServerSettings,
                  icon: Icon(Icons.settings, color: Colors.white),
                  tooltip: 'Cấu hình Server URL',
                ),
              ],
            ),
          ),
          Expanded(
            child: RefreshIndicator(
              onRefresh: _loadExams,
              child: ListView(
                padding: EdgeInsets.all(16),
                children: [
                  // Student Info Card
                  Container(
                    padding: EdgeInsets.all(16),
                    decoration: BoxDecoration(
                      color: Color(AppColors.surface),
                      borderRadius: BorderRadius.circular(14),
                      border: Border.all(color: Color(AppColors.border)),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Thông tin thí sinh',
                          style: TextStyle(
                            fontSize: 13,
                            fontWeight: FontWeight.w600,
                            color: Color(AppColors.text),
                          ),
                        ),
                        SizedBox(height: 10),
                        Row(
                          children: [
                            Expanded(
                              flex: 2,
                              child: TextField(
                                controller: _codeCtrl,
                                onChanged: (_) => setState(() {}),
                                decoration: InputDecoration(
                                  labelText: 'MSSV',
                                  isDense: true,
                                  filled: true,
                                  fillColor: Color(AppColors.bg),
                                  border: OutlineInputBorder(
                                    borderRadius: BorderRadius.circular(10),
                                    borderSide: BorderSide(color: Color(AppColors.border)),
                                  ),
                                ),
                              ),
                            ),
                            SizedBox(width: 10),
                            Expanded(
                              flex: 3,
                              child: TextField(
                                controller: _nameCtrl,
                                onChanged: (_) => setState(() {}),
                                decoration: InputDecoration(
                                  labelText: 'Họ và tên',
                                  isDense: true,
                                  filled: true,
                                  fillColor: Color(AppColors.bg),
                                  border: OutlineInputBorder(
                                    borderRadius: BorderRadius.circular(10),
                                    borderSide: BorderSide(color: Color(AppColors.border)),
                                  ),
                                ),
                              ),
                            ),
                          ],
                        ),
                      ],
                    ),
                  ),
                  SizedBox(height: 18),
                  Text(
                    'Đề thi đang mở (${_exams.length})',
                    style: TextStyle(
                      fontSize: 15,
                      fontWeight: FontWeight.bold,
                      color: Color(AppColors.text),
                    ),
                  ),
                  SizedBox(height: 10),
                  if (_loading)
                    Padding(
                      padding: EdgeInsets.symmetric(vertical: 40),
                      child: Center(child: CircularProgressIndicator()),
                    )
                  else if (_error != null)
                    Container(
                      padding: EdgeInsets.all(16),
                      decoration: BoxDecoration(
                        color: Color(AppColors.dangerSoft),
                        borderRadius: BorderRadius.circular(12),
                      ),
                      child: Column(
                        children: [
                          Text(
                            'Không kết nối được server: $_error',
                            style: TextStyle(color: Color(AppColors.danger)),
                          ),
                          SizedBox(height: 8),
                          OutlinedButton(
                            onPressed: _loadExams,
                            child: Text('Thử lại'),
                          ),
                        ],
                      ),
                    )
                  else if (_exams.isEmpty)
                    Container(
                      padding: EdgeInsets.all(24),
                      decoration: BoxDecoration(
                        color: Color(AppColors.surface),
                        borderRadius: BorderRadius.circular(14),
                        border: Border.all(color: Color(AppColors.border)),
                      ),
                      child: Center(
                        child: Text(
                          'Hiện chưa có đề thi nào được giảng viên xuất bản.\nKéo xuống để làm mới.',
                          textAlign: TextAlign.center,
                          style: TextStyle(color: Color(AppColors.muted)),
                        ),
                      ),
                    )
                  else
                    ..._exams.map(
                      (exam) => Container(
                        margin: EdgeInsets.only(bottom: 14),
                        padding: EdgeInsets.all(16),
                        decoration: BoxDecoration(
                          color: Color(AppColors.surface),
                          borderRadius: BorderRadius.circular(16),
                          border: Border.all(color: Color(AppColors.border)),
                        ),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              exam.title,
                              style: TextStyle(
                                fontSize: 16,
                                fontWeight: FontWeight.bold,
                                color: Color(AppColors.text),
                              ),
                            ),
                            if (exam.description != null && exam.description!.isNotEmpty) ...[
                              SizedBox(height: 4),
                              Text(
                                exam.description!,
                                style: TextStyle(fontSize: 12, color: Color(AppColors.muted)),
                              ),
                            ],
                            SizedBox(height: 12),
                            Row(
                              children: [
                                _badge(
                                  '${exam.durationMinutes} phút',
                                  Color(AppColors.primary),
                                  Color(AppColors.primarySoft),
                                  Icons.timer_outlined,
                                ),
                                SizedBox(width: 8),
                                _badge(
                                  '${exam.totalQuestions} câu',
                                  Color(AppColors.success),
                                  Color(AppColors.successSoft),
                                  Icons.quiz_outlined,
                                ),
                              ],
                            ),
                            SizedBox(height: 14),
                            SizedBox(
                              width: double.infinity,
                              child: ElevatedButton(
                                style: ElevatedButton.styleFrom(
                                  backgroundColor: Color(AppColors.primary),
                                  foregroundColor: Colors.white,
                                  padding: EdgeInsets.symmetric(vertical: 12),
                                  shape: RoundedRectangleBorder(
                                    borderRadius: BorderRadius.circular(10),
                                  ),
                                ),
                                onPressed: () => _startExam(exam),
                                child: Text(
                                  'Bắt đầu thi ngay',
                                  style: TextStyle(fontWeight: FontWeight.w600, fontSize: 14),
                                ),
                              ),
                            ),
                          ],
                        ),
                      ),
                    ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}
