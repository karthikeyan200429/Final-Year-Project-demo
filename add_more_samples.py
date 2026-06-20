import os
from PIL import Image, ImageDraw, ImageFont

def generate_perfect_sample(text, output_path, font_path="C:\\Windows\\Fonts\\Nirmala.ttc", font_size=50):
    # Ensure directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Create an image with a white background
    img = Image.new('RGB', (1000, 250), color=(255, 255, 255))
    d = ImageDraw.Draw(img)
    
    # Try to load the font
    try:
        # TTC files need an index, usually 0 for the first font in the collection
        font = ImageFont.truetype(font_path, font_size, index=0)
    except Exception as e:
        print(f"Failed to load font {font_path}: {e}")
        return
        
    # Draw the text in black
    d.text((50, 100), text, font=font, fill=(0, 0, 0))
    
    # Save the image
    img.save(output_path)
    print(f"✅ Generated 100% accurate sample: {output_path}")

# Add Tamil and English
samples = {
    "tamil_sample.png": "இது ஒரு தெளிவான தமிழ் உரை.",
    "english_sample.png": "This is a clear English text for OCR testing.",
}

for filename, text in samples.items():
    generate_perfect_sample(text, f"target_language_samples/{filename}")

print("\nTamil and English samples added to 'target_language_samples/'.")
