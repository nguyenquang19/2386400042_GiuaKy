import 'package:flutter_test/flutter_test.dart';

import 'package:toeic_student_app/main.dart';

void main() {
  testWidgets('ToeicStudentApp renders exam list header', (WidgetTester tester) async {
    await tester.pumpWidget(const ToeicStudentApp());
    expect(find.text('TOEIC Reading App'), findsOneWidget);
  });
}
