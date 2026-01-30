# Models Directory

This directory should contain your trained TensorFlow Lite model for rice disease detection.

## Required Files:
- `model.tflite` - Your trained TensorFlow Lite model

## Model Requirements:
- Input: 224x224x3 RGB image (normalized 0-1)
- Output: Probability distribution over disease classes
- Classes should match the labels defined in `lib/services/disease_detection_service.dart`

## Current Labels:
1. Healthy
2. Bacterial leaf blight
3. Brown spot
4. Leaf smut

To add your model:
1. Place your `.tflite` file in this directory as `model.tflite`
2. Update the labels in `DiseaseDetectionService` if needed
3. Run `flutter pub get` to ensure assets are recognized