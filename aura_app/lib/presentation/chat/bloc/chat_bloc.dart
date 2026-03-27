import 'dart:async';
import 'package:flutter_bloc/flutter_bloc.dart';
import '../models/chat_message.dart';
import '../../../data/datasources/chat_api_service.dart';

part 'chat_event.dart';
part 'chat_state.dart';

class ChatBloc extends Bloc<ChatEvent, ChatState> {
  final ChatApiService _apiService;
  int _msgCounter = 0;

  ChatBloc({ChatApiService? apiService})
      : _apiService = apiService ?? ChatApiService(),
        super(const ChatState()) {
    on<InitOnboardingEvent>(_onInitOnboarding);
    on<SendMessageEvent>(_onSendMessage);
    on<SendImageEvent>(_onSendImage);
    on<UpgradePremiumEvent>(_onUpgradePremium);
  }

  String _nextId() => 'msg_${++_msgCounter}';

  /// Chuyển state.messages thành format API cần
  List<Map<String, String>> _toApiMessages(List<ChatMessage> messages) {
    return messages
        .where((m) => m.type != MessageType.system)
        .map((m) => {
              'role': m.sender == MessageSender.user ? 'user' : 'model',
              'content': m.content,
            })
        .toList();
  }

  Future<void> _callGeminiAndReply(Emitter<ChatState> emit) async {
    emit(state.copyWith(isTyping: true));

    try {
      final apiMessages = _toApiMessages(state.messages);
      final result = await _apiService.sendMessage(
        messages: apiMessages,
        userName: state.userName,
        botName: state.botName,
      );

      final reply = result['reply'] as String? ?? 'Xin lỗi, mình chưa hiểu. Bạn nói lại được không?';
      final newUserName = result['user_name'] as String? ?? state.userName;
      final newBotName = result['bot_name'] as String? ?? state.botName;

      final botMsg = ChatMessage(
        id: _nextId(),
        content: reply,
        sender: MessageSender.bot,
      );

      // Kiểm tra Onboarding: nếu Gemini đã xác nhận tên user
      bool onboardingDone = state.isOnboardingComplete;
      if (!onboardingDone && newUserName.isNotEmpty && newUserName != 'bạn') {
        onboardingDone = true;
      }

      emit(state.copyWith(
        messages: [...state.messages, botMsg],
        isTyping: false,
        userName: newUserName,
        botName: newBotName,
        isOnboardingComplete: onboardingDone,
      ));
    } catch (e) {
      // Fallback khi không kết nối được Backend
      final errorMsg = ChatMessage(
        id: _nextId(),
        content: '⚠️ Không thể kết nối đến server. Vui lòng kiểm tra kết nối mạng và thử lại nhé!',
        sender: MessageSender.bot,
      );
      emit(state.copyWith(
        messages: [...state.messages, errorMsg],
        isTyping: false,
      ));
    }
  }

  Future<void> _onInitOnboarding(InitOnboardingEvent event, Emitter<ChatState> emit) async {
    // Gửi tin nhắn đầu tiên để Gemini tự giới thiệu
    final initMsg = ChatMessage(
      id: _nextId(),
      content: 'Xin chào',
      sender: MessageSender.user,
      type: MessageType.system, // Ẩn tin nhắn trigger này
    );
    emit(state.copyWith(messages: [initMsg]));
    await _callGeminiAndReply(emit);
  }

  Future<void> _onSendMessage(SendMessageEvent event, Emitter<ChatState> emit) async {
    if (!state.canSendMessage) return;

    final userMsg = ChatMessage(id: _nextId(), content: event.text, sender: MessageSender.user);
    final newRemaining = state.isPremium ? state.messagesRemaining : state.messagesRemaining - 1;

    emit(state.copyWith(
      messages: [...state.messages, userMsg],
      messagesRemaining: newRemaining,
    ));

    await _callGeminiAndReply(emit);
  }

  Future<void> _onSendImage(SendImageEvent event, Emitter<ChatState> emit) async {
    if (!state.canSendMessage) return;

    // Gửi tin nhắn ảnh (hiển thị trên UI)
    final userMsg = ChatMessage(
      id: _nextId(),
      content: '📸 Mình vừa gửi ảnh để phân tích da, bạn xem giúp mình nhé!',
      sender: MessageSender.user,
      type: MessageType.image,
      imagePath: event.imagePath,
    );
    final newRemaining = state.isPremium ? state.messagesRemaining : state.messagesRemaining - 1;

    emit(state.copyWith(
      messages: [...state.messages, userMsg],
      messagesRemaining: newRemaining,
    ));

    // Tạm thời gọi text API (sau này sẽ tích hợp multipart upload cho ảnh)
    final analysisMsg = ChatMessage(
      id: _nextId(),
      content: 'Mình vừa chụp ảnh da mặt. Bạn phân tích giúp mình với nhé!',
      sender: MessageSender.user,
      type: MessageType.system,
    );
    emit(state.copyWith(messages: [...state.messages, analysisMsg]));
    await _callGeminiAndReply(emit);
  }

  void _onUpgradePremium(UpgradePremiumEvent event, Emitter<ChatState> emit) {
    emit(state.copyWith(isPremium: true, messagesRemaining: 999));
  }
}
