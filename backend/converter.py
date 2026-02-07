
from pdf2docx import Converter
from docx2pdf import convert
import os

class FileConverter:
    @staticmethod
    def pdf_to_docx(pdf_file, docx_file, progress_callback=None):
        try:
            if progress_callback:
                progress_callback("Converting PDF to DOCX...")
            cv = Converter(pdf_file)
            cv.convert(docx_file)
            cv.close()
            if progress_callback:
                progress_callback("Conversion Complete.")
        except Exception as e:
            raise e

    @staticmethod
    def docx_to_pdf(docx_file, pdf_file, progress_callback=None):
        try:
            if progress_callback:
                progress_callback("Converting DOCX to PDF...")
            # docx2pdf requires Word to be installed on Windows usually, 
            # or uses a headless COM interface.
            convert(docx_file, pdf_file)
            if progress_callback:
                progress_callback("Conversion Complete.")
        except Exception as e:
            raise e
