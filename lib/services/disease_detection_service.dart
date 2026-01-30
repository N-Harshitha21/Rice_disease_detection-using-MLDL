import 'dart:io';
import 'dart:convert';
import 'package:http/http.dart' as http;
import '../models/disease_result.dart';

class DiseaseDetectionService {
  // Backend API configuration
  static const String _localUrl = 'http://10.201.62.140:5000'; // Your computer's IP for physical device
  static const String _cloudRunUrl = 'https://rice-disease-api-fofmykz7cq-uc.a.run.app'; // Updated Cloud Run URL
  
  // Environment configuration
  static const bool useLocalBackend = true; // Set to true for local development
  
  static String get baseUrl => useLocalBackend ? _localUrl : _cloudRunUrl;
  
  bool _isHealthy = false;

  Future<void> _checkBackendHealth() async {
    try {
      print('🔄 Checking backend API health...');
      
      final response = await http.get(
        Uri.parse('$baseUrl/'),
        headers: {'Content-Type': 'application/json'},
      ).timeout(const Duration(seconds: 5));
      
      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        _isHealthy = data['model_loaded'] == true && data['classes_loaded'] == true;
        
        if (_isHealthy) {
          print('✅ Backend API is healthy with ${data['num_classes']} classes');
        } else {
          print('⚠️ Backend API is running but model not loaded properly');
        }
      } else {
        print('❌ Backend API health check failed: ${response.statusCode}');
        _isHealthy = false;
      }
    } catch (e) {
      print('❌ Cannot connect to backend API: $e');
      _isHealthy = false;
    }
  }

  Future<DiseaseResult> analyzeImage(File imageFile) async {
    try {
      // Real backend mode - connect to local server
      print('🚀 Connecting to local backend for real AI prediction...');
      
      // Check backend health first
      await _checkBackendHealth();
      
      if (!_isHealthy) {
        return DiseaseResult(
          diseaseName: 'Backend Unavailable',
          confidence: 0.0,
          description: 'Cannot connect to the disease detection backend. Please ensure the server is running.',
          symptoms: const ['Backend service not available'],
          treatments: const ['Check internet connection', 'Verify backend server is running', 'Contact support if issue persists'],
          severity: 'N/A',
        );
      }

      // Convert image to base64
      final bytes = await imageFile.readAsBytes();
      final base64Image = base64Encode(bytes);

      // Make API request
      print('🔄 Sending image to backend for analysis...');
      print('📍 API URL: $baseUrl/predict');
      print('📦 Image size: ${bytes.length} bytes');
      
      final response = await http.post(
        Uri.parse('$baseUrl/predict'),
        headers: {'Content-Type': 'application/json'},
        body: json.encode({'image': base64Image}),
      ).timeout(const Duration(minutes: 3)); // Increased timeout for first request (model loading)
      
      print('📊 Response status: ${response.statusCode}');
      print('📄 Response body: ${response.body}');

      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        
        if (data['success'] == true) {
          print('✅ Prediction received: ${data['predicted_disease']} (${(data['confidence'] * 100).toStringAsFixed(1)}%)');
          
          return DiseaseResult(
            diseaseName: data['formatted_name'] ?? data['predicted_disease'],
            confidence: (data['confidence'] as num).toDouble(),
            description: data['description'] ?? 'No description available.',
            symptoms: List<String>.from(data['symptoms'] ?? []),
            treatments: List<String>.from(data['treatments'] ?? []),
            severity: data['severity'] ?? 'Unknown',
          );
        } else {
          throw Exception(data['message'] ?? 'Prediction failed');
        }
      } else {
        throw Exception('Server returned ${response.statusCode}: ${response.body}');
      }
      
    } catch (e) {
      print('❌ Error analyzing image: $e');
      return DiseaseResult(
        diseaseName: 'Analysis Failed',
        confidence: 0.0,
        description: 'Failed to analyze the image. Error: ${e.toString()}',
        symptoms: const ['Image analysis error'],
        treatments: const ['Try again with a clearer image', 'Check network connection', 'Restart the app'],
        severity: 'N/A',
      );
    }
  }
}
