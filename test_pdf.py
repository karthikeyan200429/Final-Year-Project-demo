import os
import sys

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from ocr.extractor import generate_pdf
import uuid

# Sample texts
samples = [
    # Hindi
    {
        "lang": "hin",
        "text": "नमस्ते, यह हिन्दी (Hindi) का परीक्षण है।",
        "output": "test_hindi.pdf"
    },
    # Tamil
    {
        "lang": "tam",
        "text": "வணக்கம், இது தமிழ் (Tamil) மொழியின் சோதனை.",
        "output": "test_tamil.pdf"
    },
    # Telugu
    {
        "lang": "tel",
        "text": "నమస్కారం, ఇది తెలుగు (Telugu) పరీక్ష.",
        "output": "test_telugu.pdf"
    },
    # Combined
    {
        "lang": "tam+eng",
        "text": "வணக்கம்! This is a combined Tamil and English test.",
        "output": "test_combined.pdf"
    }
]

dummy_img = r"e:\Final year project\backend\uploads\test_dummy.png"
# Create a dummy blank file if it doesn't exist
if not os.path.exists(dummy_img):
    os.makedirs(os.path.dirname(dummy_img), exist_ok=True)
    with open(dummy_img, "wb") as f:
        f.write(b"")

print("--- Multi-language PDF Support Test ---")

for sample in samples:
    print(f"Testing {sample['lang']}...")
    try:
        generate_pdf(sample['text'], dummy_img, sample['output'], lang=sample['lang'])
        print(f"✅ Success! Generated {sample['output']}")
    except Exception as e:
        print(f"❌ Failed {sample['lang']}: {e}")

print("\nTests complete. Please verify the generated PDFs.")
