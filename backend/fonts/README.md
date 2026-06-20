# Font Resources for Unicode Support

To properly render Indian regional languages (Hindi, Tamil, Telugu, etc.) in the PDF reports, you need to provide a Unicode-capable TrueType font (`.ttf`).

### Recommended Fonts
- **Hindi/Marathi/Sanskrit**: Nirmala.ttf, Mangal.ttf
- **Tamil**: Latha.ttf, Nirmala.ttf
- **Telugu**: Gautami.ttf, Nirmala.ttf
- **General (Multi-language)**: Arial Unicode MS, Noto Sans Indic

### Instructions
1. Download or copy a compatible `.ttf` file.
2. Place it in this directory: `backend/fonts/`
3. Rename it to `Nirmala.ttf` (or update `backend/ocr/extractor.py` to match the filename).

If no font is found, the system will fallback to **Helvetica**, which may not display Indic characters correctly.
