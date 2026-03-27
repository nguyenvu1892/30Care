import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:camera/camera.dart';
import '../../../core/theme/app_colors.dart';
import '../bloc/skin_analysis_bloc.dart';
import 'scanning_screen.dart';

class SkinAnalysisScreen extends StatelessWidget {
  const SkinAnalysisScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return BlocProvider(
      create: (context) => SkinAnalysisBloc()..add(StartCameraEvent()),
      child: const _CameraView(),
    );
  }
}

class _CameraView extends StatelessWidget {
  const _CameraView();

  @override
  Widget build(BuildContext context) {
    return BlocConsumer<SkinAnalysisBloc, SkinAnalysisState>(
      listener: (context, state) {
        if (state is ScanningState) {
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
      builder: (context, state) {
        if (state is SkinAnalysisInitial) {
          return const Scaffold(
            backgroundColor: Colors.black,
            body: Center(child: CircularProgressIndicator(color: AppColors.primary)),
          );
        }

        if (state is CameraErrorState) {
          return Scaffold(
            backgroundColor: AppColors.background,
            appBar: AppBar(title: const Text('Lỗi Camera')),
            body: Center(child: Text(state.message)),
          );
        }

        if (state is CameraReadyState) {
          final bloc = context.read<SkinAnalysisBloc>();
          if (bloc.cameraController == null) return const SizedBox.shrink();

          return Scaffold(
            backgroundColor: Colors.black,
            extendBodyBehindAppBar: true,
            appBar: AppBar(
              backgroundColor: Colors.transparent,
              elevation: 0,
              iconTheme: const IconThemeData(color: Colors.white),
              title: const Text(
                'Self-Care Camera',
                style: TextStyle(color: Colors.white),
              ),
            ),
            body: Stack(
              children: [
                SizedBox.expand(
                  child: CameraPreview(bloc.cameraController!),
                ),
                // Lưới chỉ dẫn khuôn mặt
                Center(
                  child: Container(
                    width: 250,
                    height: 350,
                    decoration: BoxDecoration(
                      border: Border.all(color: AppColors.primaryLight, width: 2),
                      borderRadius: BorderRadius.all(Radius.elliptical(125, 175)),
                    ),
                    child: Align(
                      alignment: Alignment.bottomCenter,
                      child: Padding(
                        padding: const EdgeInsets.only(bottom: 20),
                        child: Text(
                          'Đặt khuôn mặt vào đây',
                          style: TextStyle(color: Colors.white, shadows: [
                            Shadow(color: Colors.black45, blurRadius: 4)
                          ]),
                        ),
                      ),
                    ),
                  ),
                ),
                // Nút chụp ảnh
                Align(
                  alignment: Alignment.bottomCenter,
                  child: Padding(
                    padding: const EdgeInsets.only(bottom: 40),
                    child: GestureDetector(
                      onTap: () {
                        bloc.add(CaptureImageEvent());
                      },
                      child: Container(
                        width: 70,
                        height: 70,
                        decoration: BoxDecoration(
                          shape: BoxShape.circle,
                          border: Border.all(color: Colors.white, width: 4),
                        ),
                        child: Center(
                          child: Container(
                            width: 55,
                            height: 55,
                            decoration: const BoxDecoration(
                              shape: BoxShape.circle,
                              color: Colors.white,
                            ),
                          ),
                        ),
                      ),
                    ),
                  ),
                ),
              ],
            ),
          );
        }

        return const Scaffold(body: SizedBox.shrink());
      },
    );
  }
}
