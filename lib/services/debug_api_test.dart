import 'dart:convert';
import 'package:http/http.dart' as http;

Future<void> testApiDirectly() async {
  print('🧪 Testing API directly from Flutter...');
  
  const String apiUrl = 'https://rice-disease-api-fofmykz7cq-uc.a.run.app';
  
  try {
    // Test health endpoint first
    print('1. Testing health endpoint...');
    final healthResponse = await http.get(
      Uri.parse('$apiUrl/'),
      headers: {'Content-Type': 'application/json'},
    ).timeout(const Duration(seconds: 30));
    
    print('Health Status: ${healthResponse.statusCode}');
    print('Health Response: ${healthResponse.body}');
    
    if (healthResponse.statusCode == 200) {
      final healthData = json.decode(healthResponse.body);
      print('✅ Health OK: Model loaded = ${healthData['model_loaded']}');
    }
    
    // Test prediction endpoint
    print('\n2. Testing prediction endpoint...');
    final testImage = 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==';
    
    final predictResponse = await http.post(
      Uri.parse('$apiUrl/predict'),
      headers: {'Content-Type': 'application/json'},
      body: json.encode({'image': testImage}),
    ).timeout(const Duration(minutes: 3));
    
    print('Predict Status: ${predictResponse.statusCode}');
    print('Predict Response: ${predictResponse.body}');
    
    if (predictResponse.statusCode == 200) {
      final predictData = json.decode(predictResponse.body);
      print('✅ Prediction Success: ${predictData['success']}');
      if (predictData['success']) {
        print('Disease: ${predictData['formatted_name']}');
        print('Confidence: ${predictData['confidence']}');
      }
    }
    
  } catch (e) {
    print('❌ Error: $e');
  }
}