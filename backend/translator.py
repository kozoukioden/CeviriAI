
import os
from deep_translator import GoogleTranslator
from docx import Document
from pptx import Presentation
# Helper to read PDF text (very basic, preserving layout is hard for translation without expensive tools)
# For this "professional" requirement, we'll try to use layout-preserving libraries if possible,
# but reliably translating PDF inplace is extremely difficult.
# Strategy: Convert PDF to Docx -> Translate Docx -> Convert back to PDF (if requested) or keep as Docx.
from pdf2docx import Converter as Pdf2DocxConverter

class DocumentTranslator:
    def __init__(self):
        self.translator = GoogleTranslator(source='auto', target='en')

    def set_target_language(self, lang_code):
        # lang_code examples: 'en', 'tr', 'de'
        self.translator = GoogleTranslator(source='auto', target=lang_code)

    def translate_text(self, text):
        if not text or not text.strip():
            return text
        # Google Translate has limits per chunk (5000 chars usually). 
        # deep_translator handles some splitting, but let's be safe.
        try:
            return self.translator.translate(text)
        except Exception as e:
            print(f"Translation error: {e}")
            return text

    def translate_docx(self, input_path, output_path, progress_callback=None):
        doc = Document(input_path)
        
        # Translate Paragraphs
        total_elements = len(doc.paragraphs) + len(doc.tables)
        processed = 0

        if progress_callback:
            progress_callback(0, "Translating Paragraphs...")

        for p in doc.paragraphs:
            if p.text.strip():
                # We translate runs to try and keep some formatting, but often order gets messed up.
                # Safer for "readability" is translating whole paragraph text.
                # But requirement says "keep formatting".
                # Let's try translating the whole paragraph text and replacing it.
                # Ideally, we iterate runs, but word order changes in translation (e.g. TR->EN).
                # Replacing paragraph text is the most robust "simple" way.
                translated = self.translate_text(p.text)
                p.text = translated
            processed += 1
            if progress_callback and processed % 10 == 0:
                progress_callback(processed / total_elements * 100, f"Translating... {int(processed/total_elements*100)}%")

        # Translate Tables
        if progress_callback:
            progress_callback(50, "Translating Tables...")
            
        for table in doc.tables:
            for row in table.rows:
                for cell in table.cells:
                    if cell.text.strip():
                        # Recursively translate paragraphs in cell
                        for p in cell.paragraphs:
                            if p.text.strip():
                                p.text = self.translate_text(p.text)
            processed += 1
            if progress_callback:
                 progress_callback(processed / total_elements * 100, f"Translating... {int(processed/total_elements*100)}%")

        doc.save(output_path)
        if progress_callback:
            progress_callback(100, "Done.")

    def translate_pptx(self, input_path, output_path, progress_callback=None):
        prs = Presentation(input_path)
        total_slides = len(prs.slides)
        
        for i, slide in enumerate(prs.slides):
            if progress_callback:
                progress_callback((i / total_slides) * 100, f"Translating Slide {i+1}...")
                
            for shape in slide.shapes:
                if not shape.has_text_frame:
                    continue
                for paragraph in shape.text_frame.paragraphs:
                    for run in paragraph.runs:
                        if run.text.strip():
                            run.text = self.translate_text(run.text)
                            
        prs.save(output_path)
        if progress_callback:
            progress_callback(100, "Done.")
            
    def translate_pdf_as_docx(self, input_path, output_path, progress_callback=None):
        # 1. Convert PDF to Docx
        if progress_callback:
            progress_callback(10, "Converting PDF to DOCX for translation...")
            
        temp_docx = input_path + ".temp.docx"
        cv = Pdf2DocxConverter(input_path)
        cv.convert(temp_docx)
        cv.close()
        
        # 2. Translate Docx
        if progress_callback:
            progress_callback(30, "Translating Converted DOCX...")
            
        self.translate_docx(temp_docx, output_path, progress_callback)
        
        # Cleanup
        if os.path.exists(temp_docx):
            os.remove(temp_docx)
