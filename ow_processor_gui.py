import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import threading
import os
from ow_processor import OWProcessor

class OWProcessorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("OW Object Vergelijker")
        self.root.geometry("800x600")
        
        self.processor = OWProcessor()
        self.setup_ui()
    
    def setup_ui(self):
        # Main frame
        main_frame = tk.Frame(self.root, padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = tk.Label(main_frame, text="OW Object Vergelijker", 
                              font=("Arial", 16, "bold"))
        title_label.pack(pady=(0, 20))
        
        # File selection frame
        file_frame = tk.LabelFrame(main_frame, text="Bestand Selectie", padx=10, pady=10)
        file_frame.pack(fill=tk.X, pady=(0, 20))
        
        # ZIP 1 selection
        tk.Label(file_frame, text="Eerste ZIP bestand:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.zip1_var = tk.StringVar()
        tk.Entry(file_frame, textvariable=self.zip1_var, width=50).grid(row=0, column=1, padx=5, pady=5)
        tk.Button(file_frame, text="Bladeren", command=self.browse_zip1).grid(row=0, column=2, pady=5)
        
        # ZIP 2 selection
        tk.Label(file_frame, text="Tweede ZIP bestand:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.zip2_var = tk.StringVar()
        tk.Entry(file_frame, textvariable=self.zip2_var, width=50).grid(row=1, column=1, padx=5, pady=5)
        tk.Button(file_frame, text="Bladeren", command=self.browse_zip2).grid(row=1, column=2, pady=5)
        
        # Output directory selection
        tk.Label(file_frame, text="Output directory:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.output_var = tk.StringVar()
        tk.Entry(file_frame, textvariable=self.output_var, width=50).grid(row=2, column=1, padx=5, pady=5)
        tk.Button(file_frame, text="Bladeren", command=self.browse_output).grid(row=2, column=2, pady=5)
        
        # Process button
        self.process_button = tk.Button(main_frame, text="Start Verwerking", 
                                       command=self.start_processing, 
                                       bg="green", fg="white", font=("Arial", 12, "bold"))
        self.process_button.pack(pady=20)
        
        # Progress label
        self.progress_label = tk.Label(main_frame, text="", font=("Arial", 10))
        self.progress_label.pack()
        
        # Report text area
        report_frame = tk.LabelFrame(main_frame, text="Rapport", padx=10, pady=10)
        report_frame.pack(fill=tk.BOTH, expand=True, pady=(20, 0))
        
        self.report_text = scrolledtext.ScrolledText(report_frame, height=15)
        self.report_text.pack(fill=tk.BOTH, expand=True)
    
    def browse_zip1(self):
        filename = filedialog.askopenfilename(
            title="Selecteer eerste ZIP bestand",
            filetypes=[("ZIP files", "*.zip"), ("All files", "*.*")]
        )
        if filename:
            self.zip1_var.set(filename)
    
    def browse_zip2(self):
        filename = filedialog.askopenfilename(
            title="Selecteer tweede ZIP bestand",
            filetypes=[("ZIP files", "*.zip"), ("All files", "*.*")]
        )
        if filename:
            self.zip2_var.set(filename)
    
    def browse_output(self):
        directory = filedialog.askdirectory(title="Selecteer output directory")
        if directory:
            self.output_var.set(directory)
    
    def start_processing(self):
        # Validate inputs
        if not self.zip1_var.get() or not self.zip2_var.get() or not self.output_var.get():
            messagebox.showerror("Fout", "Selecteer alle benodigde bestanden en output directory")
            return
        
        if not os.path.exists(self.zip1_var.get()):
            messagebox.showerror("Fout", "Eerste ZIP bestand bestaat niet")
            return
        
        if not os.path.exists(self.zip2_var.get()):
            messagebox.showerror("Fout", "Tweede ZIP bestand bestaat niet")
            return
        
        # Disable button and show progress
        self.process_button.config(state=tk.DISABLED, text="Verwerking...")
        self.progress_label.config(text="Verwerking gestart...")
        self.report_text.delete(1.0, tk.END)
        
        # Start processing in separate thread
        thread = threading.Thread(target=self.process_files)
        thread.daemon = True
        thread.start()
    
    def process_files(self):
        try:
            # Create output directory
            os.makedirs(self.output_var.get(), exist_ok=True)
            
            # Process files
            report = self.processor.process_zip_files(
                self.zip1_var.get(),
                self.zip2_var.get(),
                self.output_var.get()
            )
            
            # Update UI in main thread
            self.root.after(0, self.processing_complete, report)
            
        except Exception as e:
            self.root.after(0, self.processing_error, str(e))
    
    def processing_complete(self, report):
        self.report_text.delete(1.0, tk.END)
        self.report_text.insert(1.0, report)
        self.progress_label.config(text="Verwerking voltooid!")
        self.process_button.config(state=tk.NORMAL, text="Start Verwerking")
        
        messagebox.showinfo("Succes", "Verwerking voltooid! Bekijk het rapport hieronder.")
    
    def processing_error(self, error_message):
        self.progress_label.config(text="Fout tijdens verwerking")
        self.process_button.config(state=tk.NORMAL, text="Start Verwerking")
        
        messagebox.showerror("Fout", f"Er is een fout opgetreden:\n{error_message}")

def main():
    root = tk.Tk()
    app = OWProcessorGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main() 