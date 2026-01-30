/// API Configuration for Rice Disease Detection App
class ApiConfig {
  // Backend URLs
  static const String localUrl = 'http://localhost:5000';
  static const String cloudRunUrl = 'https://rice-disease-api-fofmykz7cq-uc.a.run.app'; // Updated with actual Cloud Run URL
  
  // Environment settings
  static const bool isDevelopment = true; // Set to true for local development
  
  // Get the appropriate base URL
  static String get baseUrl => isDevelopment ? localUrl : cloudRunUrl;
  
  // API endpoints
  static String get healthEndpoint => '$baseUrl/';
  static String get predictEndpoint => '$baseUrl/predict';
  
  // Request configuration
  static const Duration requestTimeout = Duration(minutes: 3); // Increased for first request
  static const Duration healthCheckTimeout = Duration(seconds: 5);
  
  // Headers
  static const Map<String, String> defaultHeaders = {
    'Content-Type': 'application/json',
  };
}