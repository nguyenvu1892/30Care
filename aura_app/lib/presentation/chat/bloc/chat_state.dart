part of 'chat_bloc.dart';

enum OnboardingStep { askName, askBotName, complete }

class ChatState {
  final List<ChatMessage> messages;
  final bool isTyping;
  final int messagesRemaining;
  final int maxFreeMessages;
  final bool isPremium;
  final String userName;
  final String botName;
  final OnboardingStep onboardingStep;
  final bool isOnboardingComplete;

  const ChatState({
    this.messages = const [],
    this.isTyping = false,
    this.messagesRemaining = 15,
    this.maxFreeMessages = 15,
    this.isPremium = false,
    this.userName = '',
    this.botName = 'Aura',
    this.onboardingStep = OnboardingStep.askName,
    this.isOnboardingComplete = false,
  });

  bool get canSendMessage => isPremium || messagesRemaining > 0;

  ChatState copyWith({
    List<ChatMessage>? messages,
    bool? isTyping,
    int? messagesRemaining,
    int? maxFreeMessages,
    bool? isPremium,
    String? userName,
    String? botName,
    OnboardingStep? onboardingStep,
    bool? isOnboardingComplete,
  }) {
    return ChatState(
      messages: messages ?? this.messages,
      isTyping: isTyping ?? this.isTyping,
      messagesRemaining: messagesRemaining ?? this.messagesRemaining,
      maxFreeMessages: maxFreeMessages ?? this.maxFreeMessages,
      isPremium: isPremium ?? this.isPremium,
      userName: userName ?? this.userName,
      botName: botName ?? this.botName,
      onboardingStep: onboardingStep ?? this.onboardingStep,
      isOnboardingComplete: isOnboardingComplete ?? this.isOnboardingComplete,
    );
  }
}
