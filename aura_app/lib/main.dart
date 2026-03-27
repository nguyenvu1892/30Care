import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'core/theme/app_theme.dart';
import 'presentation/chat/bloc/chat_bloc.dart';
import 'presentation/chat/screens/chat_screen.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(const AuraBeautyApp());
}

class AuraBeautyApp extends StatelessWidget {
  const AuraBeautyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MultiBlocProvider(
      providers: [
        BlocProvider<ChatBloc>(create: (_) => ChatBloc()..add(InitOnboardingEvent())),
      ],
      child: MaterialApp(
        title: 'Aura',
        theme: AppTheme.lightTheme,
        home: const ChatScreen(),
        debugShowCheckedModeBanner: false,
      ),
    );
  }
}
