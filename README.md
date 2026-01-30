# Rice Disease Detection App 🌾

A Flutter mobile application for detecting diseases in rice leaves using machine learning. This app allows users to capture or select images of rice leaves and get instant disease detection results with treatment recommendations.

## Features ✨

- **Image Capture & Selection**: Take photos with camera or select from gallery
- **AI-Powered Disease Detection**: Uses TensorFlow Lite for on-device inference
- **Disease Information**: Detailed descriptions, symptoms, and treatment recommendations
- **User-Friendly Interface**: Clean, intuitive design with Material Design
- **Offline Capability**: Works without internet connection once model is loaded

## Supported Rice Diseases 🦠

1. **Healthy** - No disease detected
2. **Bacterial Leaf Blight** - Caused by Xanthomonas oryzae
3. **Brown Spot** - Fungal disease with brown lesions
4. **Leaf Smut** - Fungal infection with black spots

## Screenshots 📱

The app features:
- Home screen with image selection options
- Image preview and analysis interface
- Detailed results screen with disease information
- Treatment recommendations and symptoms

## Setup Instructions 🚀

### Prerequisites
- Flutter SDK (3.8.1 or higher)
- Dart SDK
- Android Studio / VS Code
- Android device or emulator

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd rice_disease_app
   ```

2. **Install dependencies**
   ```bash
   flutter pub get
   ```

3. **Add your trained model** (Required for full functionality)
   - Place your trained TensorFlow Lite model as `assets/models/model.tflite`
   - Update labels in `lib/services/disease_detection_service.dart` if needed

4. **Run the app**
   ```bash
   flutter run
   ```

## Project Structure 📁

```
lib/
├── main.dart                 # App entry point
├── models/
│   └── disease_result.dart   # Data model for detection results
├── screens/
│   ├── home_screen.dart      # Main screen with image selection
│   └── result_screen.dart    # Results display screen
├── services/
│   └── disease_detection_service.dart  # ML inference service
└── utils/
    └── image_utils.dart      # Image processing utilities

assets/
├── images/                   # Sample images (optional)
└── models/                   # TensorFlow Lite model location
```

## Dependencies 📦

- `flutter`: Framework
- `image_picker`: Camera and gallery access
- `image`: Image processing
- `tflite_flutter`: TensorFlow Lite inference
- `http`: Network requests
- `path_provider`: File system access
- `shared_preferences`: Local storage

## Model Requirements 🤖

The app expects a TensorFlow Lite model with:
- **Input**: 224x224x3 RGB images (normalized to 0-1)
- **Output**: Probability distribution over disease classes
- **Format**: `.tflite` file placed in `assets/models/model.tflite`

## Building & Testing 🧪

```bash
# Run tests
flutter test

# Analyze code
flutter analyze

# Build APK
flutter build apk

# Build for iOS
flutter build ios
```

## Contributing 🤝

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License 📄

This project is licensed under the MIT License - see the LICENSE file for details.

## Support 💬

For questions or support, please open an issue in the repository.

---

Built with ❤️ using Flutter
