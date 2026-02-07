
import whisper
import os
import threading
import torch

class Transcriber:
    def __init__(self):
        self.model = None
        self.current_model_name = None
        self.stop_event = threading.Event()

    def load_model(self, model_name="base"):
        """Loads the Whisper model if not already loaded."""
        if self.model is None or self.current_model_name != model_name:
            print(f"Loading model: {model_name}...")
            # Use CUDA if available, otherwise CPU
            device = "cuda" if torch.cuda.is_available() else "cpu"
            print(f"Using device: {device}")
            self.model = whisper.load_model(model_name, device=device)
            self.current_model_name = model_name
            print(f"Model {model_name} loaded.")

    def transcribe(self, file_path, model_name="base", progress_callback=None):
        """
        Transcribes audio/video file.
        progress_callback: A function that takes a string message (or float progress if we could track it).
        Whisper doesn't natively support granular progress bars easily without low-level hacks,
        so we'll simulate "Processing" states or use verbose capture if needed.
        """
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")

            self.load_model(model_name)
            
            if progress_callback:
                progress_callback("Model Loaded. starting transcription... (This make take time for large files)")

            # Run transcription
            # fp16=False is safer for CPU to avoid warnings, though Whisper handles it.
            result = self.model.transcribe(file_path, fp16=torch.cuda.is_available())
            
            if progress_callback:
                progress_callback("Transcription completed.")
                
            return result["text"]

        except Exception as e:
            if progress_callback:
                progress_callback(f"Error: {str(e)}")
            raise e
