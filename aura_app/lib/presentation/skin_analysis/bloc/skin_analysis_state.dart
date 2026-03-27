part of 'skin_analysis_bloc.dart';

abstract class SkinAnalysisState {}

class SkinAnalysisInitial extends SkinAnalysisState {}

class CameraReadyState extends SkinAnalysisState {}

class CameraErrorState extends SkinAnalysisState {
  final String message;
  CameraErrorState(this.message);
}

class ImageCapturedState extends SkinAnalysisState {
  final String imagePath;
  ImageCapturedState(this.imagePath);
}

class ScanningState extends SkinAnalysisState {}

class AnalysisCompleteState extends SkinAnalysisState {
  final Map<String, dynamic> results;
  AnalysisCompleteState(this.results);
}

class AnalysisErrorState extends SkinAnalysisState {
  final String message;
  AnalysisErrorState(this.message);
}
