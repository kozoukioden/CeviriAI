
import customtkinter as ctk
import os
import threading
from tkinter import filedialog, messagebox
from backend.transcriber import Transcriber
from backend.translator import DocumentTranslator

# Tema Ayarları - Koyu Mavi Profesyonel Tema
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")

# Dil Sözlüğü
TRANSLATIONS = {
    "en": {
        "title": "Ceviri AI - Professional Suite",
        "transcribe_tab": "Transcribe",
        "translator_tab": "Doc Translator",
        "lang_label": "Interface Lang:",
        "transcribe_title": "AI Transcription (Audio/Video)",
        "select_file_media": "Select File (Audio/Video)",
        "model_label": "Model Accuracy:",
        "start_transcribe": "Start Transcription",
        "save_txt": "Save as TXT",
        "translator_title": "Document Translator (Preserve Format)",
        "select_doc": "Select Document",
        "target_lang": "Target Language:",
        "translate_btn": "Translate Document",
        "ready": "Ready",
        "processing": "Processing...",
        "done": "Done.",
        "error": "Error",
        "model_hint": "Tiny: Fastest/Lowest Accuracy | Large: Slowest/Best Accuracy",
        "success": "Success",
        "no_file": "No file selected",
        "warn_no_file": "Please select a file first."
    },
    "tr": {
        "title": "Çeviri AI - Profesyonel Paket",
        "transcribe_tab": "Deşifre (Ses/Video)",
        "translator_tab": "Belge Çeviri",
        "lang_label": "Arayüz Dili:",
        "transcribe_title": "Yapay Zeka Deşifre (Ses ve Video)",
        "select_file_media": "Dosya Seç (Ses/Video)",
        "model_label": "Model Doğruluğu:",
        "start_transcribe": "Çeviriyi Başlat",
        "save_txt": "TXT Olarak Kaydet",
        "translator_title": "Belge Çevirici (Formatı Korur)",
        "select_doc": "Belge Seç",
        "target_lang": "Hedef Dil:",
        "translate_btn": "Belgeyi Çevir",
        "ready": "Hazır",
        "processing": "İşleniyor...",
        "done": "Tamamlandı.",
        "error": "Hata",
        "model_hint": "Tiny: En Hızlı/Düşük | Large: En Yavaş/Yüksek Doğruluk",
        "success": "Başarılı",
        "no_file": "Dosya seçilmedi",
        "warn_no_file": "Lütfen önce bir dosya seçin."
    }
}

class CeviriApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.geometry("1100x750")
        self.current_lang = "tr" # Varsayılan Türkçe olsun
        
        self.texts = TRANSLATIONS[self.current_lang]

        # Configure Grid
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # -- Sidebar --
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(5, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="CEVIRI AI", font=ctk.CTkFont(size=24, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        self.sidebar_button_1 = ctk.CTkButton(self.sidebar_frame, command=self.show_transcribe_frame)
        self.sidebar_button_1.grid(row=1, column=0, padx=20, pady=10)

        self.sidebar_button_2 = ctk.CTkButton(self.sidebar_frame, command=self.show_translate_frame)
        self.sidebar_button_2.grid(row=2, column=0, padx=20, pady=10)
        
        # Language
        self.language_label = ctk.CTkLabel(self.sidebar_frame, anchor="w")
        self.language_label.grid(row=6, column=0, padx=20, pady=(10, 0))
        self.language_menu = ctk.CTkOptionMenu(self.sidebar_frame, values=["Türkçe", "English"], command=self.change_ui_language)
        self.language_menu.set("Türkçe")
        self.language_menu.grid(row=7, column=0, padx=20, pady=(10, 20))

        # Frames
        self.transcribe_frame = TranscribeFrame(self)
        self.translate_frame = TranslateFrame(self)

        self.configure_colors()
        self.update_ui_text()
        self.show_transcribe_frame()

    def configure_colors(self):
        self.configure(fg_color="#0a192f")
        self.sidebar_frame.configure(fg_color="#112240")
        for btn in [self.sidebar_button_1, self.sidebar_button_2]:
            btn.configure(fg_color="#1f4068", hover_color="#162e4d")

    def update_ui_text(self):
        t = self.texts
        self.title(t["title"])
        self.sidebar_button_1.configure(text=t["transcribe_tab"])
        self.sidebar_button_2.configure(text=t["translator_tab"])
        self.language_label.configure(text=t["lang_label"])
        
        # Update Frames
        self.transcribe_frame.update_text(t)
        self.translate_frame.update_text(t)

    def change_ui_language(self, choice):
        self.current_lang = "en" if choice == "English" else "tr"
        self.texts = TRANSLATIONS[self.current_lang]
        self.update_ui_text()

    def show_transcribe_frame(self):
        self.hide_all_frames()
        self.transcribe_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)

    def show_translate_frame(self):
        self.hide_all_frames()
        self.translate_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)

    def hide_all_frames(self):
        self.transcribe_frame.grid_forget()
        self.translate_frame.grid_forget()

class TranscribeFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.transcriber = Transcriber()
        self.file_path = None
        self.texts = {}

        self.label_title = ctk.CTkLabel(self, font=ctk.CTkFont(size=20, weight="bold"))
        self.label_title.grid(row=0, column=0, padx=10, pady=(10, 20), sticky="w")

        self.btn_select = ctk.CTkButton(self, command=self.select_file)
        self.btn_select.grid(row=1, column=0, pady=10, sticky="w")
        self.lbl_filename = ctk.CTkLabel(self, text="")
        self.lbl_filename.grid(row=1, column=1, padx=10, sticky="w")

        self.lbl_model = ctk.CTkLabel(self)
        self.lbl_model.grid(row=2, column=0, pady=10, sticky="w")
        
        # Model Hint Label
        self.lbl_model_hint = ctk.CTkLabel(self, text="", text_color="gray", font=("Arial", 12, "italic"))
        self.lbl_model_hint.grid(row=3, column=0, columnspan=2, sticky="w", padx=10)

        self.cb_model = ctk.CTkComboBox(self, values=["tiny", "base", "small", "medium", "large"])
        self.cb_model.set("base")
        self.cb_model.grid(row=2, column=1, padx=10, sticky="w")

        self.btn_start = ctk.CTkButton(self, fg_color="#28a745", hover_color="#218838", command=self.start_transcription)
        self.btn_start.grid(row=4, column=0, pady=20, sticky="w")

        self.progressbar = ctk.CTkProgressBar(self)
        self.progressbar.grid(row=5, column=0, columnspan=2, pady=10, sticky="ew")
        self.progressbar.set(0)
        
        self.lbl_status = ctk.CTkLabel(self, text="")
        self.lbl_status.grid(row=6, column=0, columnspan=2, sticky="w")

        self.textbox = ctk.CTkTextbox(self, height=300)
        self.textbox.grid(row=7, column=0, columnspan=2, sticky="nsew", pady=10)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(7, weight=1)
        
        self.btn_save = ctk.CTkButton(self, command=self.save_txt)
        self.btn_save.grid(row=8, column=0, pady=10, sticky="w")

    def update_text(self, t):
        self.texts = t
        self.label_title.configure(text=t["transcribe_title"])
        self.btn_select.configure(text=t["select_file_media"])
        self.lbl_model.configure(text=t["model_label"])
        self.lbl_model_hint.configure(text=t["model_hint"])
        self.btn_start.configure(text=t["start_transcribe"])
        self.btn_save.configure(text=t["save_txt"])
        self.lbl_status.configure(text=t["ready"])
        self.lbl_filename.configure(text=t["no_file"] if not self.file_path else os.path.basename(self.file_path))

    def select_file(self):
        # Added m4a and other extensive formats
        media_types = "*.m4a *.mp3 *.wav *.mp4 *.mkv *.avi *.flac *.ogg *.wma *.aac *.mov *.wmv"
        path = filedialog.askopenfilename(filetypes=[("Media Files", media_types), ("All", "*.*")])
        if path:
            self.file_path = path
            self.lbl_filename.configure(text=os.path.basename(path))

    def start_transcription(self):
        if not self.file_path:
            messagebox.showwarning("!", self.texts["warn_no_file"])
            return
        model_name = self.cb_model.get()
        self.btn_start.configure(state="disabled")
        self.progressbar.start()
        self.lbl_status.configure(text=self.texts["processing"])
        
        def run():
            try:
                def cb(msg): self.lbl_status.configure(text=msg)
                text = self.transcriber.transcribe(self.file_path, model_name, cb)
                self.textbox.delete("0.0", "end")
                self.textbox.insert("0.0", text)
                self.lbl_status.configure(text=self.texts["done"])
                messagebox.showinfo(self.texts["success"], self.texts["done"])
            except Exception as e:
                self.lbl_status.configure(text=f"{self.texts['error']}: {str(e)}")
                messagebox.showerror(self.texts["error"], str(e))
            finally:
                self.progressbar.stop()
                self.progressbar.set(1)
                self.btn_start.configure(state="normal")
        threading.Thread(target=run, daemon=True).start()

    def save_txt(self):
        text = self.textbox.get("0.0", "end")
        if not text.strip(): return
        path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("TXT", "*.txt")])
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)

class TranslateFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.translator = DocumentTranslator()
        self.file_path = None
        self.texts = {}

        self.lbl_title = ctk.CTkLabel(self, font=ctk.CTkFont(size=20, weight="bold"))
        self.lbl_title.grid(row=0, column=0, padx=10, pady=(10, 20), sticky="w")

        self.btn_select = ctk.CTkButton(self, command=self.select_file)
        self.btn_select.grid(row=1, column=0, pady=10, sticky="w")
        self.lbl_filename = ctk.CTkLabel(self, text="")
        self.lbl_filename.grid(row=1, column=1, padx=10, sticky="w")

        self.lbl_lang = ctk.CTkLabel(self)
        self.lbl_lang.grid(row=2, column=0, pady=10, sticky="w")
        self.cb_lang = ctk.CTkComboBox(self, values=["en", "tr", "de", "fr", "es", "ru"])
        self.cb_lang.set("tr")
        self.cb_lang.grid(row=2, column=1, padx=10, sticky="w")
        
        self.btn_process = ctk.CTkButton(self, command=self.start_translation)
        self.btn_process.grid(row=3, column=0, pady=20, sticky="w")

        self.progressbar = ctk.CTkProgressBar(self)
        self.progressbar.grid(row=4, column=0, columnspan=2, pady=10, sticky="ew")
        self.progressbar.set(0)
        
        self.lbl_status = ctk.CTkLabel(self, text="")
        self.lbl_status.grid(row=5, column=0, columnspan=2, sticky="w")

    def update_text(self, t):
        self.texts = t
        self.lbl_title.configure(text=t["translator_title"])
        self.btn_select.configure(text=t["select_doc"])
        self.lbl_lang.configure(text=t["target_lang"])
        self.btn_process.configure(text=t["translate_btn"])
        self.lbl_status.configure(text=t["ready"])
        self.lbl_filename.configure(text=t["no_file"] if not self.file_path else os.path.basename(self.file_path))

    def select_file(self):
        path = filedialog.askopenfilename(filetypes=[("Docs", "*.docx *.pdf *.pptx")])
        if path:
            self.file_path = path
            self.lbl_filename.configure(text=os.path.basename(path))

    def start_translation(self):
        if not self.file_path: return
        target_lang = self.cb_lang.get()
        self.translator.set_target_language(target_lang)
        base, ext = os.path.splitext(self.file_path)
        output_path = f"{base}_translated_{target_lang}{ext}"
        self.btn_process.configure(state="disabled")
        
        def run():
            try:
                def cb(p, m):
                    self.progressbar.set(p/100)
                    self.lbl_status.configure(text=m)
                
                if ext == ".docx": self.translator.translate_docx(self.file_path, output_path, cb)
                elif ext == ".pptx": self.translator.translate_pptx(self.file_path, output_path, cb)
                elif ext == ".pdf":
                    new_out = f"{base}_translated_{target_lang}.docx"
                    self.translator.translate_pdf_as_docx(self.file_path, new_out, cb)
                    output_path = new_out
                
                self.lbl_status.configure(text=f"{self.texts['done']} {os.path.basename(output_path)}")
                messagebox.showinfo(self.texts["success"], os.path.basename(output_path))
            except Exception as e:
                self.lbl_status.configure(text=str(e))
            finally:
                self.btn_process.configure(state="normal")
        threading.Thread(target=run, daemon=True).start()
