import 'package:dio/dio.dart';

class ChatApiService {
  // Đổi URL này khi deploy production
  static const String _baseUrl = 'http://10.0.2.2:8000'; // Android Emulator → localhost
  
  final Dio _dio;

  ChatApiService({Dio? dio})
      : _dio = dio ?? Dio(BaseOptions(
          baseUrl: _baseUrl,
          connectTimeout: const Duration(seconds: 15),
          receiveTimeout: const Duration(seconds: 30),
          headers: {'Content-Type': 'application/json'},
        ));

  /// Set Firebase Auth token cho mọi request
  void setAuthToken(String token) {
    _dio.options.headers['Authorization'] = 'Bearer $token';
  }

  /// POST /api/v1/chat — Gửi tin nhắn đến Gemini AI Agent
  Future<Map<String, dynamic>> sendMessage({
    required List<Map<String, String>> messages,
    required String userName,
    required String botName,
  }) async {
    try {
      final response = await _dio.post('/api/v1/chat', data: {
        'messages': messages,
        'user_name': userName,
        'bot_name': botName,
      });
      return response.data as Map<String, dynamic>;
    } on DioException catch (e) {
      if (e.response != null) {
        throw Exception('Server error: ${e.response?.statusCode} - ${e.response?.data}');
      }
      throw Exception('Network error: ${e.message}');
    }
  }
}
