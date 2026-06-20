import os
import urllib.request

tessdata_dir = r"e:\Final year project\backend\tessdata"
eng_path = os.path.join(tessdata_dir, "eng.traineddata")

if not os.path.exists(eng_path):
    print("Downloading eng.traineddata to tessdata directory...")
    # Using tessdata_fast for speed and small size
    url = "https://github.com/tesseract-ocr/tessdata_fast/raw/main/eng.traineddata"
    urllib.request.urlretrieve(url, eng_path)
    print("Download complete.")
else:
    print("eng.traineddata already exists.")
