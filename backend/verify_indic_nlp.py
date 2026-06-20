import sys
import os

# Add backend to path for imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__))))

from ocr.indic_nlp import IndicProcessor

def test_normalization():
    print("Testing Indic Normalization (Hindi)...")
    hindi_text = "हिन्दी भाषा" 
    # Example of a case with nuktas that should be normalized
    hindi_with_nukta = "क़लम" # Qalam with nukta
    
    normalized = IndicProcessor.normalize(hindi_with_nukta, 'hin')
    print(f"Original: {hindi_with_nukta}")
    print(f"Normalized: {normalized}")
    
    if normalized:
        print("✅ Normalization check passed.")
    else:
        print("❌ Normalization check failed.")

def test_nlp_engine():
    from ocr.nlp_engine import NLPEngine
    print("\nTesting NLP Engine Pipeline (Tamil)...")
    tamil_text = "தமிழ் மொழி"
    cleaned, entities = NLPEngine.process(tamil_text, 'tam')
    print(f"Cleaned: {cleaned}")
    print(f"Entities: {entities}")
    
    if cleaned:
        print("✅ NLP Engine check passed.")
    else:
        print("❌ NLP Engine check failed.")

if __name__ == "__main__":
    try:
        test_normalization()
        test_nlp_engine()
    except Exception as e:
        print(f"Verification Script Error: {e}")
