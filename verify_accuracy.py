import os
import pytesseract
from PIL import Image

def test_ocr(image_path, lang):
    try:
        img = Image.open(image_path)
        # Use local tessdata if available
        tessdata_dir = os.path.join(os.getcwd(), 'tessdata')
        config = f'--tessdata-dir "{tessdata_dir}"' if os.path.exists(tessdata_dir) else ''
        
        text = pytesseract.image_to_string(img, lang=lang, config=config)
        return text.strip()
    except Exception as e:
        return f"Error: {e}"

samples = [
    ('target_language_samples/marathi_sample.png', 'mar', 'Marathi'),
    ('target_language_samples/odia_sample.png', 'ori', 'Odia'),
    ('target_language_samples/sanskrit_sample.png', 'san', 'Sanskrit'),
    ('target_language_samples/tamil_sample.png', 'tam', 'Tamil'),
    ('target_language_samples/english_sample.png', 'eng', 'English')
]

print("--- OCR Accuracy Verification ---")
for path, lang, name in samples:
    print(f"\n[{name}] ({lang}):")
    result = test_ocr(path, lang)
    print(f"Result: {result}")
print("\n--- End of Report ---")
