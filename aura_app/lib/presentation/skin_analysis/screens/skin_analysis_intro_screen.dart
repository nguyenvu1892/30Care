import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import '../../../core/theme/app_colors.dart';
import '../bloc/skin_analysis_bloc.dart';
import 'skin_analysis_screen.dart'; // Màn hình Camera thực tế
import 'scanning_screen.dart'; // Để chuyển hướng khi chọn ảnh từ thư viện

class SkinAnalysisIntroScreen extends StatelessWidget {
  const SkinAnalysisIntroScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return BlocProvider(
      create: (_) => SkinAnalysisBloc(),
      child: const _IntroView(),
    );
  }
}

class _IntroView extends StatelessWidget {
  const _IntroView();

  @override
  Widget build(BuildContext context) {
    return BlocListener<SkinAnalysisBloc, SkinAnalysisState>(
      listener: (context, state) {
        if (state is ScanningState) {
          // Khi chọn ảnh từ thư viện xong, nhảy sang màn Scanning
          Navigator.pushReplacement(
            context,
            MaterialPageRoute(
              builder: (_) => BlocProvider.value(
                value: context.read<SkinAnalysisBloc>(),
                child: const ScanningScreen(),
              ),
            ),
          );
        }
      },
      child: Scaffold(
        backgroundColor: AppColors.background,
        appBar: AppBar(
          title: const Text('Phân tích da AI'),
          leading: IconButton(
            icon: const Icon(Icons.arrow_back),
            onPressed: () => Navigator.pop(context),
          ),
        ),
        body: SafeArea(
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 24.0, vertical: 32.0),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.center,
              children: [
                const Spacer(),
                Container(
                  width: 140,
                  height: 140,
                  decoration: BoxDecoration(
                    color: AppColors.primaryLight.withOpacity(0.3),
                    shape: BoxShape.circle,
                  ),
                  child: const Center(
                    child: Icon(Icons.face_retouching_natural, size: 70, color: AppColors.primary),
                  ),
                ),
                const SizedBox(height: 32),
                Text(
                  'Thấu hiểu làn da của bạn',
                  textAlign: TextAlign.center,
                  style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                    fontWeight: FontWeight.w600,
                    color: AppColors.textMain,
                  ),
                ),
                const SizedBox(height: 16),
                Text(
                  'Aura sử dụng AI để chụp và phân tích tình trạng da chi tiết, từ đó đưa ra lời khuyên được cá nhân hóa dành riêng cho bạn.',
                  textAlign: TextAlign.center,
                  style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                    color: AppColors.textMuted,
                    height: 1.6,
                  ),
                ),
                const Spacer(),
                
                // Microcopy bảo mật
                Text(
                  'Đừng lo lắng, ảnh của bạn được bảo mật tuyệt đối và chỉ dùng để Aura giúp bạn hiểu làn da của mình hơn. ✨',
                  textAlign: TextAlign.center,
                  style: Theme.of(context).textTheme.bodySmall?.copyWith(
                    color: AppColors.textMuted.withOpacity(0.8),
                    fontStyle: FontStyle.italic,
                  ),
                ),
                const SizedBox(height: 24),
                
                // Nút chọn hành động
                SizedBox(
                  width: double.infinity,
                  height: 56,
                  child: ElevatedButton(
                    onPressed: () {
                      // Chuyển sang màn hình Camera để chụp trực tiếp
                      Navigator.push(
                        context,
                        MaterialPageRoute(builder: (_) => const SkinAnalysisScreen()),
                      );
                    },
                    style: ElevatedButton.styleFrom(
                      backgroundColor: AppColors.primary,
                      foregroundColor: Colors.white,
                      elevation: 0,
                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
                    ),
                    child: const Text('Chụp ảnh trực tiếp', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w600)),
                  ),
                ),
                const SizedBox(height: 16),
                SizedBox(
                  width: double.infinity,
                  height: 56,
                  child: OutlinedButton(
                    onPressed: () {
                      // Gọi event mở thư viện ảnh
                      context.read<SkinAnalysisBloc>().add(PickImageFromGalleryEvent());
                    },
                    style: OutlinedButton.styleFrom(
                      foregroundColor: AppColors.primary,
                      side: const BorderSide(color: AppColors.primary),
                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
                    ),
                    child: const Text('Tải ảnh từ thư viện', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w600)),
                  ),
                ),
                const SizedBox(height: 16),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
