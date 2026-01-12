import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import PyPDF2
import pyttsx3
import threading
import os

class AudiobookApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF to Audiobook v2.0")
        self.root.geometry("500x450")
        
        # Initialize Text-to-Speech Engine
        self.engine = pyttsx3.init()
        self.file_path = ""

        # --- UI LAYOUT ---
        
        # 1. Title
        title_label = tk.Label(root, text="PDF to Audiobook Converter", font=("Arial", 16, "bold"))
        title_label.pack(pady=20)

        # 2. File Selection
        self.file_label = tk.Label(root, text="No file selected", fg="gray")
        self.file_label.pack(pady=5)
        
        browse_btn = tk.Button(root, text="Select PDF File", command=self.select_file, bg="#ddd")
        browse_btn.pack(pady=5)

        # 3. Voice Selection
        voice_frame = tk.LabelFrame(root, text="Voice Settings", padx=10, pady=10)
        voice_frame.pack(fill="x", padx=20, pady=10)

        tk.Label(voice_frame, text="Select Voice:").grid(row=0, column=0, padx=5, sticky="w")
        
        # Get available voices
        self.voices = self.engine.getProperty('voices')
        voice_names = [f"{v.name}" for v in self.voices]
        
        self.voice_var = tk.StringVar()
        self.voice_dropdown = ttk.Combobox(voice_frame, textvariable=self.voice_var, values=voice_names, state="readonly")
        if voice_names:
            self.voice_dropdown.current(0) # Select first voice by default
        self.voice_dropdown.grid(row=0, column=1, padx=5, sticky="ew")

        # 4. Page Range
        range_frame = tk.LabelFrame(root, text="Page Range", padx=10, pady=10)
        range_frame.pack(fill="x", padx=20, pady=10)

        tk.Label(range_frame, text="Start Page:").grid(row=0, column=0, padx=5)
        self.start_page_entry = tk.Entry(range_frame, width=10)
        self.start_page_entry.insert(0, "1")
        self.start_page_entry.grid(row=0, column=1, padx=5)

        tk.Label(range_frame, text="End Page:").grid(row=0, column=2, padx=5)
        self.end_page_entry = tk.Entry(range_frame, width=10) # Leave empty for 'End'
        self.end_page_entry.grid(row=0, column=3, padx=5)
        
        tk.Label(range_frame, text="(Leave End Page empty for all)").grid(row=1, column=0, columnspan=4, pady=5, sticky="w")

        # 5. Convert Button
        self.convert_btn = tk.Button(root, text="Convert to Audio", command=self.start_conversion, bg="#4CAF50", fg="white", font=("Arial", 12, "bold"))
        self.convert_btn.pack(pady=20, ipadx=10)

        # Status Label
        self.status_label = tk.Label(root, text="Ready", fg="blue")
        self.status_label.pack(side="bottom", pady=10)

    def select_file(self):
        filetypes = (('PDF files', '*.pdf'), ('All files', '*.*'))
        filename = filedialog.askopenfilename(title='Open a file', initialdir='/', filetypes=filetypes)
        if filename:
            self.file_path = filename
            self.file_label.config(text=os.path.basename(filename), fg="black")

    def start_conversion(self):
        """Runs the conversion in a separate thread to keep UI responsive"""
        if not self.file_path:
            messagebox.showwarning("Warning", "Please select a PDF file first!")
            return
        
        # Disable button to prevent double clicks
        self.convert_btn.config(state="disabled", text="Processing...")
        self.status_label.config(text="Extracting text and converting...")
        
        # Threading prevents the window from freezing while processing
        threading.Thread(target=self.convert_process).start()

    def convert_process(self):
        try:
            # 1. Setup Voice
            selected_voice_name = self.voice_var.get()
            for voice in self.voices:
                if voice.name == selected_voice_name:
                    self.engine.setProperty('voice', voice.id)
                    break
            
            # 2. Read PDF
            with open(self.file_path, 'rb') as book:
                pdf_reader = PyPDF2.PdfReader(book)
                total_pages = len(pdf_reader.pages)
                
                # 3. Handle Page Range
                try:
                    start = int(self.start_page_entry.get()) - 1 # Convert 1-based to 0-based
                    if start < 0: start = 0
                except ValueError:
                    start = 0

                end_input = self.end_page_entry.get()
                if end_input.strip() == "":
                    end = total_pages
                else:
                    try:
                        end = int(end_input)
                        if end > total_pages: end = total_pages
                    except ValueError:
                        end = total_pages

                # 4. Extract Text
                full_text = ""
                for page_num in range(start, end):
                    page = pdf_reader.pages[page_num]
                    text = page.extract_text()
                    if text:
                        full_text += text + " "
            
            # 5. Save Audio
            if full_text.strip() == "":
                raise Exception("No text could be extracted from these pages.")

            save_path = os.path.splitext(self.file_path)[0] + "_audiobook.mp3"
            self.engine.save_to_file(full_text, save_path)
            self.engine.runAndWait()
            
            self.status_label.config(text=f"Saved: {os.path.basename(save_path)}")
            messagebox.showinfo("Success", "Audiobook created successfully!")

        except Exception as e:
            self.status_label.config(text="Error occurred")
            messagebox.showerror("Error", str(e))
            
        finally:
            # Re-enable button
            self.convert_btn.config(state="normal", text="Convert to Audio")

if __name__ == "__main__":
    root = tk.Tk()
    app = AudiobookApp(root)
    root.mainloop()