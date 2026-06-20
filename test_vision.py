import cv2
import numpy as np
import sys
import os

# Append project dir so we can import backend module
sys.path.append(os.path.abspath('e:/Final year project/backend'))
from ocr.preprocess import preprocess_image

def create_test_image(path):
    # Create white canvas
    img = np.full((300, 600, 3), 255, dtype=np.uint8)
    
    # Add some text
    font = cv2.FONT_HERSHEY_SIMPLEX
    cv2.putText(img, 'Test Handwriting OCR', (50, 150), font, 1.5, (0, 0, 0), 2, cv2.LINE_AA)
    
    # Add strong tilt (deskew test)
    M = cv2.getRotationMatrix2D((300, 150), 10, 1)
    img = cv2.warpAffine(img, M, (600, 300), borderValue=(255,255,255))
    
    # Add shadow/stains (illumination test)
    shadow = np.zeros_like(img, dtype=np.float32)
    shadow[:, :300] = 50 # Darken left half
    img = np.clip(img.astype(np.float32) - shadow, 0, 255).astype(np.uint8)
    
    cv2.imwrite(path, img)

def main():
    test_in = 'e:/Final year project/test_input.png'
    test_out = 'e:/Final year project/test_output.png'
    
    print("Creating test image...")
    create_test_image(test_in)
    
    print("Running preprocess_image()...")
    # This returns a PIL image
    result_pil = preprocess_image(test_in)
    
    print("Saving result...")
    result_pil.save(test_out)
    print("Success! No runtime errors.")

if __name__ == '__main__':
    main()
