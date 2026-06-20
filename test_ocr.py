import sys
import os
import traceback

sys.path.append(os.path.abspath('e:/Final year project/backend'))
from ocr.preprocess import preprocess_image
from ocr.extractor import extract_text, generate_pdf
from ocr.nlp_engine import NLPEngine

def main():
    try:
        file_path = "e:/Final year project/test_input.png"
        print("Preprocessing image...")
        processed_img = preprocess_image(file_path)
        
        print("Extracting text via Tesseract...")
        text = extract_text(processed_img, lang='eng')
        print(f"Raw Text Extracted: {repr(text[:50])}...")
        
        print("Running NLP Engine...")
        cleaned_text, extracted_entities = NLPEngine.process(text)
        print(f"Entities: {extracted_entities}")
        
        pdf_path = "e:/Final year project/test_output.pdf"
        print("Generating PDF...")
        generate_pdf(cleaned_text, file_path, pdf_path)
        print("Success!")
    except Exception as e:
        print("ERROR OCCURRED:")
        traceback.print_exc()

if __name__ == '__main__':
    main()
