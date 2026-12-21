import 'package:shared_preferences/shared_preferences.dart';

class ApiConfig {
  static const String _baseUrlKey = 'toeic_api_base_url';
  // Default host alias for Genymotion Android Emulator connecting to localhost:8000
  // (Android Studio Emulator uses 10.0.2.2:8000; real phone on Wi-Fi uses your LAN IP)
  static const String defaultBaseUrl = 'http://10.0.3.2:8000/api/v1';

  static Future<String> getBaseUrl() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getString(_baseUrlKey) ?? defaultBaseUrl;
  }

  static Future<void> setBaseUrl(String url) async {
    final prefs = await SharedPreferences.getInstance();
    var cleaned = url.trim();
    if (cleaned.endsWith('/')) {
      cleaned = cleaned.substring(0, cleaned.length - 1);
    }
    await prefs.setString(_baseUrlKey, cleaned);
  }
}

class AppColors {
  static const int primary = 0xFF2563EB;
  static const int primarySoft = 0xFFEFF6FF;
  static const int success = 0xFF16A34A;
  static const int successSoft = 0xFFDCFCE7;
  static const int warning = 0xFFD97706;
  static const int warningSoft = 0xFFFEF3C7;
  static const int danger = 0xFFDC2626;
  static const int dangerSoft = 0xFFFEE2E2;
  static const int bg = 0xFFF8FAFC;
  static const int surface = 0xFFFFFFFF;
  static const int border = 0xFFE2E8F0;
  static const int text = 0xFF0F172A;
  static const int muted = 0xFF475569;
}
