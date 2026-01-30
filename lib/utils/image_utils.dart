import 'dart:typed_data';
import 'package:image/image.dart' as img;

class ImageUtils {
  // Convert an image to Float32List normalized to 0..1 with NHWC layout
  static Float32List imageToFloat32List(img.Image image) {
    final int width = image.width;
    final int height = image.height;
    final Float32List convertedBytes = Float32List(width * height * 3);
    int pixelIndex = 0;

    for (int y = 0; y < height; y++) {
      for (int x = 0; x < width; x++) {
        final pixel = image.getPixel(x, y);
        final r = pixel.r / 255.0;
        final g = pixel.g / 255.0;
        final b = pixel.b / 255.0;
        convertedBytes[pixelIndex++] = r;
        convertedBytes[pixelIndex++] = g;
        convertedBytes[pixelIndex++] = b;
      }
    }

    return convertedBytes;
  }
}
