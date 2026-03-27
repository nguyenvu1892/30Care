import 'dart:async';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:camera/camera.dart';
import 'package:image_picker/image_picker.dart';

part 'skin_analysis_event.dart';
part 'skin_analysis_state.dart';

class SkinAnalysisBloc extends Bloc<SkinAnalysisEvent, SkinAnalysisState> {
  CameraController? cameraController;
  List<CameraDescription> cameras = [];
  final ImagePicker _picker = ImagePicker();

  SkinAnalysisBloc() : super(SkinAnalysisInitial()) {
    on<StartCameraEvent>(_onStartCamera);
    on<CaptureImageEvent>(_onCaptureImage);
    on<PickImageFromGalleryEvent>(_onPickImageFromGallery);
    on<ImageChosenEvent>(_onImageChosen);
    on<AnalyzeImageEvent>(_onAnalyzeImage);
  }

  Future<void> _onStartCamera(StartCameraEvent event, Emitter<SkinAnalysisState> emit) async {
    try {
      cameras = await availableCameras();
      if (cameras.isEmpty) {
        emit(CameraErrorState("No cameras found"));
        return;
      }

      final frontCamera = cameras.firstWhere(
        (c) => c.lensDirection == CameraLensDirection.front,
        orElse: () => cameras.first,
      );

      cameraController = CameraController(
        frontCamera,
        ResolutionPreset.medium,
        enableAudio: false,
      );

      await cameraController!.initialize();
      emit(CameraReadyState());
    } catch (e) {
      emit(CameraErrorState(e.toString()));
    }
  }

  Future<void> _onCaptureImage(CaptureImageEvent event, Emitter<SkinAnalysisState> emit) async {
    if (cameraController == null || !cameraController!.value.isInitialized) return;

    try {
      final XFile file = await cameraController!.takePicture();
      add(ImageChosenEvent(file.path));
    } catch (e) {
      emit(CameraErrorState(e.toString()));
    }
  }

  Future<void> _onPickImageFromGallery(PickImageFromGalleryEvent event, Emitter<SkinAnalysisState> emit) async {
    try {
      final XFile? image = await _picker.pickImage(source: ImageSource.gallery);
      if (image != null) {
        add(ImageChosenEvent(image.path));
      }
    } catch (e) {
      emit(CameraErrorState("Không thể mở thư viện ảnh: $e"));
    }
  }

  Future<void> _onImageChosen(ImageChosenEvent event, Emitter<SkinAnalysisState> emit) async {
    emit(ImageCapturedState(event.imagePath));
    add(AnalyzeImageEvent(event.imagePath));
  }

  Future<void> _onAnalyzeImage(AnalyzeImageEvent event, Emitter<SkinAnalysisState> emit) async {
    emit(ScanningState());
    
    // Giả lập thời gian quét AI trên Client/Server
    await Future.delayed(const Duration(seconds: 3));

    emit(AnalysisCompleteState({
      "score": 85,
      "type": "Da khô (Hỗn hợp thiên khô)",
      "concerns": ["Thiếu ẩm vùng chữ U", "Quầng thâm mắt nhẹ"],
      "recommendation_title": "Gợi ý cho làn da của bạn",
      "mock_products": [
        {
          "name": "Serum HA B5 Phục Hồi Tầng Sâu",
          "brand": "Aura Labs",
          "imageUrl": "https://via.placeholder.com/150/FDFBF7/B76E79?text=Serum+HA",
          "affiliateUrl": "https://shopee.vn/mock-affiliate-link-1"
        },
        {
          "name": "Kem Dưỡng Khóa Ẩm Ceramide",
          "brand": "Aura Labs",
          "imageUrl": "https://via.placeholder.com/150/FDFBF7/B76E79?text=Ceramide+Cream",
          "affiliateUrl": "https://shopee.vn/mock-affiliate-link-2"
        }
      ]
    }));
  }

  @override
  Future<void> close() {
    cameraController?.dispose();
    return super.close();
  }
}
