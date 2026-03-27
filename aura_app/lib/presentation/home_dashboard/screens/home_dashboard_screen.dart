import 'package:flutter/material.dart';
import '../../../core/theme/app_colors.dart';
import '../widgets/daily_checkin_card.dart';
import '../widgets/habit_tracker_section.dart';
import '../widgets/daily_quote_card.dart';
import '../../skin_analysis/screens/skin_analysis_intro_screen.dart';

class HomeDashboardScreen extends StatelessWidget {
  const HomeDashboardScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.background,
      appBar: AppBar(
        title: const Text('Aura'),
        actions: [
          IconButton(
            icon: const Icon(Icons.notifications_none_rounded),
            onPressed: () {},
          ),
          const SizedBox(width: 8),
        ],
      ),
      floatingActionButton: FloatingActionButton.extended(
        onPressed: () {
          Navigator.push(context, MaterialPageRoute(builder: (_) => const SkinAnalysisIntroScreen()));
        },
        backgroundColor: AppColors.primary,
        icon: const Icon(Icons.camera_alt_outlined, color: Colors.white),
        label: const Text('Phân tích da AI', style: TextStyle(color: Colors.white, fontWeight: FontWeight.w600)),
      ),
      body: SafeArea(
        child: SingleChildScrollView(
          physics: const BouncingScrollPhysics(),
          padding: const EdgeInsets.symmetric(horizontal: 24.0, vertical: 16.0),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const _GreetingHeader(),
              const SizedBox(height: 32),
              
              const DailyCheckinCard(),
              const SizedBox(height: 32),
              
              const HabitTrackerSection(),
              const SizedBox(height: 32),
              
              const DailyQuoteCard(),
              const SizedBox(height: 40),
            ],
          ),
        ),
      ),
    );
  }
}

class _GreetingHeader extends StatelessWidget {
  const _GreetingHeader();

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Chào buổi sáng, Linh ✨',
          style: Theme.of(context).textTheme.headlineMedium?.copyWith(
            fontWeight: FontWeight.w600,
            color: AppColors.textMain,
          ),
        ),
        const SizedBox(height: 8),
        Text(
          'Dành một chút thời gian cho bản thân nhé.',
          style: Theme.of(context).textTheme.bodyLarge?.copyWith(
            color: AppColors.textMuted,
          ),
        ),
      ],
    );
  }
}
