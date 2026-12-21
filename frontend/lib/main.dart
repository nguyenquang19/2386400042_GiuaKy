import 'package:flutter/material.dart';

import 'config/api_config.dart';
import 'screens/exam_list_screen.dart';

void main() {
  runApp(const ToeicStudentApp());
}

class ToeicStudentApp extends StatelessWidget {
  const ToeicStudentApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'TOEIC Reading 2386400042',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        useMaterial3: true,
        colorScheme: ColorScheme.fromSeed(
          seedColor: Color(AppColors.primary),
          primary: Color(AppColors.primary),
          surface: Color(AppColors.surface),
        ),
        scaffoldBackgroundColor: Color(AppColors.bg),
      ),
      home: const ExamListScreen(),
    );
  }
}
