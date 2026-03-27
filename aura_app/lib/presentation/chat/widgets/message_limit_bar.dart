import 'package:flutter/material.dart';
import '../../../core/theme/app_colors.dart';

class MessageLimitBar extends StatelessWidget {
  final int remaining;
  final int max;
  final bool isPremium;
  final VoidCallback onUpgrade;

  const MessageLimitBar({
    super.key,
    required this.remaining,
    required this.max,
    required this.isPremium,
    required this.onUpgrade,
  });

  @override
  Widget build(BuildContext context) {
    if (isPremium) return const SizedBox.shrink();

    final progress = remaining / max;
    final isLow = remaining <= 3;

    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
      decoration: BoxDecoration(
        color: AppColors.surface,
        border: Border(top: BorderSide(color: AppColors.accentSeed.withOpacity(0.3))),
      ),
      child: Row(
        children: [
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              mainAxisSize: MainAxisSize.min,
              children: [
                Text(
                  remaining > 0
                      ? 'Còn $remaining/$max tin nhắn'
                      : 'Đã hết tin nhắn miễn phí',
                  style: Theme.of(context).textTheme.labelMedium?.copyWith(
                    color: isLow ? AppColors.primary : AppColors.textMuted,
                    fontWeight: isLow ? FontWeight.w600 : FontWeight.normal,
                  ),
                ),
                const SizedBox(height: 4),
                ClipRRect(
                  borderRadius: BorderRadius.circular(4),
                  child: LinearProgressIndicator(
                    value: progress,
                    backgroundColor: AppColors.accentSeed.withOpacity(0.3),
                    color: isLow ? AppColors.primary : AppColors.success,
                    minHeight: 4,
                  ),
                ),
              ],
            ),
          ),
          if (remaining <= 5) ...[
            const SizedBox(width: 12),
            TextButton(
              onPressed: onUpgrade,
              style: TextButton.styleFrom(
                foregroundColor: AppColors.primary,
                padding: const EdgeInsets.symmetric(horizontal: 12),
              ),
              child: const Text('Nâng cấp', style: TextStyle(fontWeight: FontWeight.w600)),
            ),
          ],
        ],
      ),
    );
  }
}
