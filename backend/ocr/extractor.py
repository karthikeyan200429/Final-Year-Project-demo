import pytesseract
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
import os
import fitz  # PyMuPDF
import numpy as np
import cv2
from PIL import Image

# NOTE: Set TJTesseract cmd path if not in PATH. 
# Common Windows path: r'C:\Program Files\Tesseract-OCR\tesseract.exe'
# NOTE: Set TJTesseract cmd path if not in PATH. 
# Common Windows path: r'C:\Program Files\Tesseract-OCR\tesseract.exe'
tesseract_paths = [
    r'tesseract', # Default system PATH (Linux/Docker)
    r'/usr/bin/tesseract', # Standard Linux path
    r'/usr/local/bin/tesseract', # Alternative Linux path
    r'C:\Program Files\Tesseract-OCR\tesseract.exe',
    r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
    os.path.join(os.environ.get('LOCALAPPDATA', ''), r'Programs\Tesseract-OCR\tesseract.exe')
]

for path in tesseract_paths:
    # If it's just 'tesseract', we check if it works by calling it
    if path == 'tesseract':
        import subprocess
        try:
            subprocess.run(['tesseract', '--version'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            pytesseract.pytesseract.tesseract_cmd = 'tesseract'
            break
        except:
            continue
            
    if os.path.exists(path):
        pytesseract.pytesseract.tesseract_cmd = path
        break

# Set tessdata configuration to use local directory if it exists
project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tessdata_dir = os.path.join(project_dir, 'tessdata')
tessdata_config = ""
if os.path.exists(tessdata_dir):
    # Use TESSDATA_PREFIX env var — more reliable than --tessdata-dir on Windows paths with spaces
    os.environ['TESSDATA_PREFIX'] = tessdata_dir
    print(f"✅ Using local tessdata: {tessdata_dir}")

# Font Registration for Unicode Support (Indic Languages)
FONTS_DIR = os.path.join(project_dir, 'fonts')

# Define Font Mappings for all supported languages
LANG_FONT_MAP = {
    'hin': 'NotoSansDevanagari-Regular.ttf',
    'mar': 'NotoSansDevanagari-Regular.ttf',
    'san': 'NotoSansDevanagari-Regular.ttf',
    'nep': 'NotoSansDevanagari-Regular.ttf',
    'tam': 'NotoSansTamil-Regular.ttf',
    'tel': 'NotoSansTelugu-Regular.ttf',
    'kan': 'NotoSansKannada-Regular.ttf',
    'mal': 'NotoSansMalayalam-Regular.ttf',
    'ben': 'NotoSansBengali-Regular.ttf',
    'asm': 'NotoSansBengali-Regular.ttf',
    'guj': 'NotoSansGujarati-Regular.ttf',
    'pan': 'NotoSansGurmukhi-Regular.ttf',
    'urd': 'NotoSansArabic-Regular.ttf',
    'eng': None # Defaults to Helvetica
}

# Register all available fonts
REGISTERED_FONTS = {}
for l_code, font_file in LANG_FONT_MAP.items():
    if font_file:
        font_path = os.path.join(FONTS_DIR, font_file)
        if os.path.exists(font_path):
            try:
                font_name = f"Noto_{l_code}"
                pdfmetrics.registerFont(TTFont(font_name, font_path))
                REGISTERED_FONTS[l_code] = font_name
            except Exception as e:
                print(f"Warning: Could not register font {font_file}: {e}")

# Fallback font handling
def get_font_for_lang(lang_code):
    """
    Returns the registered font name for a given language code.
    Handles composite codes like 'hin+eng' by picking the first specific script.
    """
    if not lang_code:
        return "Helvetica"
        
    codes = lang_code.split('+')
    for c in codes:
        if c in REGISTERED_FONTS:
            return REGISTERED_FONTS[c]
            
    return "Helvetica"

# Keep these for backward compatibility if needed, though get_font_for_lang is better
HAS_UNICODE_FONT = len(REGISTERED_FONTS) > 0
UNICODE_FONT_NAME = next(iter(REGISTERED_FONTS.values())) if HAS_UNICODE_FONT else "Helvetica"

def detect_document_script(image):
    """
    Uses Tesseract's OSD (Orientation and Script Detection) to determine the script of the text.
    Returns a list of recommended languages, the script name, and the confidence score.
    """
    try:
        # psm 0 is for OSD (Orientation and Script Detection)
        # Using pytesseract wrapper to get dict output
        osd = pytesseract.image_to_osd(image, output_type=pytesseract.Output.DICT, config=tessdata_config)
        script = osd.get('script', 'Latin')
        confidence = osd.get('script_conf', 0.0)
        
        # Mapping tesseract scripts to our supported languages
        script_lang_map = {
            'Latin': ['eng'],
            'Devanagari': ['hin', 'mar', 'san', 'nep'],
            'Tamil': ['tam'],
            'Telugu': ['tel'],
            'Kannada': ['kan'],
            'Malayalam': ['mal'],
            'Bengali': ['ben', 'asm'],
            'Gujarati': ['guj'],
            'Gurmukhi': ['pan'],
            'Oriya': ['ori'],
            'Arabic': ['urd']
        }
        
        # If confidence is too low, we don't return any recommendations (let user choose)
        if confidence < 5.0:
            return [], 'Unknown', confidence
            
        detected_langs = script_lang_map.get(script, [])
        
        # Only add English if it was actually detected as Latin or if it's high confidence Latin
        # But usually we recommend English as a secondary option if any script is found
        if detected_langs and 'eng' not in detected_langs:
             # Add English but at the end of recommendations
             detected_langs.append('eng')
            
        return detected_langs, script, confidence
        
    except Exception as e:
        print(f"OSD Detection failed: {e}")
        return [], 'Unknown', 0.0

def detect_document_script_from_pdf(pdf_path):
    """
    Extracts the first page of a PDF and detects its script.
    """
    try:
        doc = fitz.open(pdf_path)
        if len(doc) == 0:
            return [], 'Unknown', 0.0
            
        page = doc[0]
        pix = page.get_pixmap()
        
        # Save temp image to use preprocess_image
        temp_img_path = f"temp_pdf_page_{os.path.basename(pdf_path)}.png"
        pix.save(temp_img_path)
        
        from ocr.preprocess import preprocess_image
        pil_img = preprocess_image(temp_img_path)
        
        # Clean up temp page image
        if os.path.exists(temp_img_path):
            os.remove(temp_img_path)
             
        return detect_document_script(pil_img)
    except Exception as e:
        print(f"PDF OSD Detection failed: {e}")
        return [], 'Unknown', 0.0

def extract_text(image, lang='eng'):
    """
    Extracts text from a PIL Image object using Tesseract.
    """
    # Let exceptions propagate so app.py can catch them (e.g. TesseractNotFoundError)
    raw_text = pytesseract.image_to_string(image, lang=lang, config=tessdata_config)
    print(f"DEBUG RAW TEXT: {raw_text[:100]}...")
    return filter_text(raw_text, lang)

def extract_ocr_data(image, lang='eng'):
    """
    Returns word-level data including text, confidence, and bounding box coordinates.
    """
    # Using image_to_data for structured word-level results
    data = pytesseract.image_to_data(image, lang=lang, output_type=pytesseract.Output.DICT, config=tessdata_config)
    
    words = []
    # Filter out empty text and low-confidence non-word detections
    for i in range(len(data['text'])):
        text = data['text'][i].strip()
        if text:
            words.append({
                "text": text,
                "conf": int(data['conf'][i]),
                "left": int(data['left'][i]),
                "top": int(data['top'][i]),
                "width": int(data['width'][i]),
                "height": int(data['height'][i])
            })
    return words

def extract_text_from_pdf(pdf_path, lang='eng'):
    """
    Extracts text from a PDF file by converting pages to images and running OCR.
    Returns (full_text, ocr_data_list)
    """
    doc = fitz.open(pdf_path)
    full_text = ""
    full_ocr_data = []
    
    for page_idx, page in enumerate(doc):
        # Render page to an image
        pix = page.get_pixmap()
        
        # Convert to numpy array
        if pix.n - pix.alpha < 4: # GRAY or RGB
            if pix.n == 1:
                page_img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w)
                page_img = cv2.cvtColor(page_img, cv2.COLOR_GRAY2BGR)
            else:
                page_img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w, pix.n)
        else: # CMYK
             pix = fitz.Pixmap(fitz.csRGB, pix)
             page_img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w, pix.n)
        
        # Simple preprocessing if needed (convert to gray for better OCR)
        gray = cv2.cvtColor(page_img, cv2.COLOR_RGB2GRAY)
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        pil_img = Image.fromarray(thresh)
        
        # Extract text and data
        text = extract_text(pil_img, lang=lang)
        ocr_data = extract_ocr_data(pil_img, lang=lang)
        
        full_text += text + "\n"
        
        # Offset coordinates based on page index if necessary (or just collect all)
        # For simple review mode, just appending all words is enough if they don't overlap in display
        full_ocr_data.extend(ocr_data)
        
    return full_text, full_ocr_data

def filter_text(text, lang='eng'):
    """
    Filters text to keep only characters from the specific language script,
    plus numbers, common punctuation, and whitespace.
    Supports multiple languages (e.g. 'hin+eng').
    """
    
    # split languages if multiple are requested
    langs = lang.split('+')
    
    # Define Unicode Ranges for all supported languages
    # Source: https://unicode.org/charts/
    script_ranges = {
        'hin': [(0x0900, 0x097F)], # Devanagari (Hindi, Marathi, Nepali)
        'mar': [(0x0900, 0x097F)], # Marathi
        'san': [(0x0900, 0x097F)], # Sanskrit
        'nep': [(0x0900, 0x097F)], # Nepali
        'ben': [(0x0980, 0x09FF)], # Bengali
        'asm': [(0x0980, 0x09FF)], # Assamese
        'guj': [(0x0A80, 0x0AFF)], # Gujarati
        'pan': [(0x0A00, 0x0A7F)], # Gurmukhi (Punjabi)
        'ori': [(0x0B00, 0x0B7F)], # Oriya
        'tam': [(0x0B80, 0x0BFF)], # Tamil
        'tel': [(0x0C00, 0x0C7F)], # Telugu
        'kan': [(0x0C80, 0x0CFF)], # Kannada
        'mal': [(0x0D00, 0x0D7F)], # Malayalam
        'urd': [(0x0600, 0x06FF), (0xFB50, 0xFDFF), (0xFE70, 0xFEFF)], # Arabic/Urdu (Basic + Presentation forms)
        # Latin/English (Basic Latin + Latin-1 Supplement)
        'eng': [(0x0020, 0x007E), (0x00A0, 0x00FF)] 
    }

    valid_ranges = []
    
    # Always include basic numbers and punctuation/symbols common to all
    # Though 'eng' covers this, we add it explicitly to ensure they are kept 
    # even if 'eng' is not in the list (e.g. just 'hin').
    # Basic Latin (0x0020 - 0x007E) covers spaces, numbers, punctuation, a-z, A-Z.
    # If we strictly want ONLY Hindi characters + numbers + punctuation but NO English letters,
    # we would need more granular ranges. 
    # However, usually retaining English characters is desired even in Indian language docs 
    # (terms, headers, etc.). 
    # For strictness, let's add specific ranges for common punctuation/numbers if 'eng' is NOT requested.
    
    has_english = 'eng' in langs
    
    if not has_english:
        # Add ranges for numbers (0-9) and common punctuation
        valid_ranges.append((0x0030, 0x0039)) # 0-9
        valid_ranges.append((0x0020, 0x002F)) # Space ! " # $ % & ' ( ) * + , - . /
        valid_ranges.append((0x003A, 0x0040)) # : ; < = > ? @
        valid_ranges.append((0x005B, 0x0060)) # [ \ ] ^ _ `
        valid_ranges.append((0x007B, 0x007E)) # { | } ~
        valid_ranges.append((0x0009, 0x000D)) # Control chars (Tab, CR, LF)

    for l in langs:
        if l in script_ranges:
            valid_ranges.extend(script_ranges[l])
            
    if not valid_ranges:
        return text # If no specific ranges found (or unknown lang), return all
        
    filtered_chars = []
    for char in text:
        code = ord(char)
        is_valid = False
        
        for start, end in valid_ranges:
            if start <= code <= end:
                is_valid = True
                break
        
        # Keep newlines
        if code == 0x0A or code == 0x0D:
             is_valid = True
             
        if is_valid:
            filtered_chars.append(char)
            
    return "".join(filtered_chars)

def generate_pdf(text, image_path, output_path, lang='eng'):
    """
    Generates a professional 2-page PDF:
    Page 1: Original Document Scan
    Page 2: Extracted Text (High Fidelity / Unicode)
    """
    selected_font = get_font_for_lang(lang)
    print(f"DEBUG: Generating PDF. Text length: {len(text) if text else 0}, Language: {lang}, Font used: {selected_font}")
    
    if text:
        print(f"DEBUG: Sample text (first 50 chars): {text[:50]}")
    else:
        print("DEBUG: WARNING: Received empty text for PDF generation!")

    # Remove carriage returns that cause printing of squares in ReportLab
    if text:
        text = text.replace('\r', '')

    c = canvas.Canvas(output_path, pagesize=letter)
    width, height = letter
    
    # --- Page 1: Original Image ---
    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(width / 2, height - 50, "OCR Extraction Report - Original Scan")
    
    try:
        import uuid
        temp_img = None
        
        # If the target image is a PDF, extract the first page layout to place as a cover image
        if image_path.lower().endswith('.pdf'):
            try:
                import fitz
                doc = fitz.open(image_path)
                if len(doc) > 0:
                    pix = doc[0].get_pixmap()
                    temp_img = f"temp_cover_{uuid.uuid4()}.png"
                    pix.save(temp_img)
                    image_path = temp_img
            except Exception as pdf_e:
                print(f"Warning: Failed to extract preview from PDF: {pdf_e}")

        img = ImageReader(image_path)
        img_w, img_h = img.getSize()
        aspect = img_h / float(img_w)
        
        # Maximize image size on page 1
        display_width = width - 100
        display_height = display_width * aspect
        
        if display_height > height - 150:
            display_height = height - 150
            display_width = display_height / aspect

        c.drawImage(image_path, (width - display_width) / 2, height - 100 - display_height, 
                    width=display_width, height=display_height)
                    
        # Cleanup temporary PDF extraction
        if temp_img and os.path.exists(temp_img):
            os.remove(temp_img)

    except Exception as e:
        c.setFont("Helvetica", 12)
        c.drawString(72, height - 100, f"Original file preview could not be rendered: {e}")
    
    c.showPage() # Start Page 2

    # --- Page 2: Extracted Text ---
    # Setup Font (Specific Noto font or Fallback)
    font_main = selected_font
    
    # Use Helvetica-Bold for English title directly so it's not rendered as squares with pure Indic fonts
    c.setFont("Helvetica-Bold", 16)
    c.drawString(72, height - 50, "Extracted Text Content")
    c.setStrokeColorRGB(0.7, 0.7, 0.7)
    c.line(72, height - 60, width - 72, height - 60)
    
    # Draw Text
    text_object = c.beginText(72, height - 90)
    text_object.setFont(font_main, 11)
    text_object.setLeading(14)
    
    lines = text.split('\n')
    margin_right = 72
    max_width = width - 72 - margin_right
    
    for line in lines:
        if not line.strip():
            text_object.textLine("")
            continue
            
        # Simple word wrapping
        words = line.split(' ')
        current_line = []
        
        for word in words:
            # Check length of current line + new word
            test_line = " ".join(current_line + [word])
            if c.stringWidth(test_line, font_main, 11) < max_width:
                current_line.append(word)
            else:
                text_object.textLine(" ".join(current_line))
                current_line = [word]
                
                # Check for page overflow
                if text_object.getY() < 72:
                    c.drawText(text_object)
                    c.showPage()
                    text_object = c.beginText(72, height - 72)
                    text_object.setFont(font_main, 11)
                    text_object.setLeading(14)
                    
        if current_line:
            text_object.textLine(" ".join(current_line))

    c.drawText(text_object)
    c.save()
    return output_path
