part of 'chat_bloc.dart';

abstract class ChatEvent {}

class InitOnboardingEvent extends ChatEvent {}

class SendMessageEvent extends ChatEvent {
  final String text;
  SendMessageEvent(this.text);
}

class SendImageEvent extends ChatEvent {
  final String imagePath;
  SendImageEvent(this.imagePath);
}

class UpgradePremiumEvent extends ChatEvent {}
