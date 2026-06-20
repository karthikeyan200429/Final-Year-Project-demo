import sys
import os

sys.path.append(os.path.abspath('e:/Final year project/backend'))
from ocr.extractor import extract_text
from PIL import Image
import numpy as np

img = Image.fromarray(np.full((100, 100, 3), 255, dtype=np.uint8))
try:
    print(extract_text(img, lang='eng'))
    print("Success for eng")
except Exception as e:
    print(f"Error for eng: {e}")

try:
    print(extract_text(img, lang='hin'))
    print("Success for hin")
except Exception as e:
    print(f"Error for hin: {e}")
