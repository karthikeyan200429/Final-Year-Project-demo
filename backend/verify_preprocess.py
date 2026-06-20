
import cv2
import numpy as np
from ocr.preprocess import preprocess_image
import os

# Create a dummy image (White background, black text)
# 500x200
img = np.full((200, 500, 3), 255, dtype=np.uint8)

# Add some text
cv2.putText(img, "Handwritten Text Test", (50, 100), cv2.FONT_HERSHEY_SCRIPT_SIMPLEX, 2, (0, 0, 0), 2)

test_file = "test_preprocess.png"
cv2.imwrite(test_file, img)

print(f"Created test image: {test_file}")

try:
    pil_img = preprocess_image(test_file)
    print("Preprocessing function ran successfully.")
    print(f"Output Image mode: {pil_img.mode}")
    print(f"Output Image size: {pil_img.size}") # Should be double (~1000x400)
    
    # Optional: Save output to verify visually if user wants (we will just cleanup)
    pil_img.save("test_preprocess_out.png")
    print("Saved output to test_preprocess_out.png")
    
except Exception as e:
    print(f"FAILED: {e}")

# Cleanup
# os.remove(test_file)
# os.remove("test_preprocess_out.png")
