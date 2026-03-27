import 'package:flutter/material.dart';
import '../../../core/theme/app_colors.dart';

class HabitTrackerSection extends StatelessWidget {
  const HabitTrackerSection({super.key});

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            Text(
              'Thói quen nhỏ',
              style: Theme.of(context).textTheme.titleLarge?.copyWith(
                fontWeight: FontWeight.w600,
              ),
            ),
            TextButton(
              onPressed: () {},
              child: Text(
                'Chỉnh sửa',
                style: TextStyle(color: AppColors.primary),
              ),
            ),
          ],
        ),
        const SizedBox(height: 16),
        _buildHabitItem(
            context, 'Uống 2L nước', 'Đã uống 1.5L', Icons.water_drop_outlined, 0.75),
        const SizedBox(height: 12),
        _buildHabitItem(
            context, 'Thiền 10 phút', 'Chưa hoàn thành', Icons.self_improvement, 0.0),
        const SizedBox(height: 12),
        _buildHabitItem(
            context, 'Dưỡng ẩm ban đêm', 'Hoàn thành', Icons.nightlight_round, 1.0),
      ],
    );
  }

  Widget _buildHabitItem(
      BuildContext context, String title, String subtitle, IconData icon, double progress) {
    final isDone = progress == 1.0;
    
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: AppColors.surface,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(
          color: isDone ? AppColors.success.withOpacity(0.3) : Colors.transparent,
        ),
        boxShadow: [
          BoxShadow(
            color: AppColors.textMuted.withOpacity(0.03),
            blurRadius: 10,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: Row(
        children: [
          Container(
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: isDone ? AppColors.success.withOpacity(0.1) : AppColors.accentSeed.withOpacity(0.3),
              shape: BoxShape.circle,
            ),
            child: Icon(
              icon,
              color: isDone ? AppColors.success : AppColors.textMain,
              size: 24,
            ),
          ),
          const SizedBox(width: 16),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  title,
                  style: Theme.of(context).textTheme.titleMedium?.copyWith(
                    fontWeight: FontWeight.w500,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  subtitle,
                  style: Theme.of(context).textTheme.bodySmall?.copyWith(
                    color: isDone ? AppColors.success : AppColors.textMuted,
                  ),
                ),
              ],
            ),
          ),
          Stack(
            alignment: Alignment.center,
            children: [
              SizedBox(
                width: 32,
                height: 32,
                child: CircularProgressIndicator(
                  value: progress,
                  strokeWidth: 3,
                  backgroundColor: AppColors.background,
                  color: isDone ? AppColors.success : AppColors.primary,
                ),
              ),
              if (isDone)
                const Icon(Icons.check, size: 16, color: AppColors.success),
            ],
          ),
        ],
      ),
    );
  }
}
