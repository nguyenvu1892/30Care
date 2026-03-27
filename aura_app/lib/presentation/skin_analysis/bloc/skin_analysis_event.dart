part of 'skin_analysis_bloc.dart';

abstract class SkinAnalysisEvent {}

class StartCameraEvent extends SkinAnalysisEvent {}

class CaptureImageEvent extends SkinAnalysisEvent {}

class PickImageFromGalleryEvent extends SkinAnalysisEvent {}

class ImageChosenEvent extends SkinAnalysisEvent {
  final String imagePath;
  ImageChosenEvent(this.imagePath);
}

class AnalyzeImageEvent extends SkinAnalysisEvent {
  final String imagePath;
  AnalyzeImageEvent(this.imagePath);
}
