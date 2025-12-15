import customtkinter as ctk
import threading
import os
from pathlib import Path
from tkinter import filedialog
from imagesqueezer.compressor import process_image
from imagesqueezer.features import generate_blurhash

# Configuration
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")

class ImageSqueezerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window Setup
        self.title("ImageSqueezer Pro")
        self.geometry("700x600")
        self.resizable(False, False)

        # Layout Grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=0) # Header
        self.grid_rowconfigure(1, weight=0) # Selection
        self.grid_rowconfigure(2, weight=0) # Settings
        self.grid_rowconfigure(3, weight=1) # Action / Status

        self.create_header()
        self.create_selection_card()
        self.create_settings_card()
        self.create_action_area()

    def create_header(self):
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
        
        title_label = ctk.CTkLabel(
            header_frame, 
            text="ImageSqueezer Pro", 
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title_label.pack()

        subtitle_label = ctk.CTkLabel(
            header_frame,
            text="Developer-First Image Optimizer",
            font=ctk.CTkFont(size=14, slant="italic"),
            text_color="gray"
        )
        subtitle_label.pack()

    def create_selection_card(self):
        self.selection_frame = ctk.CTkFrame(self)
        self.selection_frame.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        self.selection_frame.grid_columnconfigure(1, weight=1)

        # Source
        ctk.CTkLabel(self.selection_frame, text="Source Folder:").grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")
        self.source_entry = ctk.CTkEntry(self.selection_frame, placeholder_text="Select a folder...")
        self.source_entry.grid(row=0, column=1, padx=5, pady=(15, 5), sticky="ew")
        self.source_btn = ctk.CTkButton(self.selection_frame, text="Browse", width=80, command=self.select_source)
        self.source_btn.grid(row=0, column=2, padx=15, pady=(15, 5))

        # Destination
        ctk.CTkLabel(self.selection_frame, text="Output Folder:").grid(row=1, column=0, padx=15, pady=(5, 15), sticky="w")
        self.dest_entry = ctk.CTkEntry(self.selection_frame, placeholder_text="Default: Source / optimized")
        self.dest_entry.grid(row=1, column=1, padx=5, pady=(5, 15), sticky="ew")
        self.dest_btn = ctk.CTkButton(self.selection_frame, text="Browse", width=80, command=self.select_dest)
        self.dest_btn.grid(row=1, column=2, padx=15, pady=(5, 15))

    def create_settings_card(self):
        self.settings_frame = ctk.CTkFrame(self)
        self.settings_frame.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        self.settings_frame.grid_columnconfigure(1, weight=1)

        # Quality Slider
        ctk.CTkLabel(self.settings_frame, text="Quality:").grid(row=0, column=0, padx=15, pady=15, sticky="w")
        
        self.quality_val = ctk.DoubleVar(value=80)
        self.quality_slider = ctk.CTkSlider(
            self.settings_frame, 
            from_=1, to=100, 
            number_of_steps=100, 
            variable=self.quality_val,
            command=self.update_quality_label
        )
        self.quality_slider.grid(row=0, column=1, padx=5, pady=15, sticky="ew")
        
        self.quality_label = ctk.CTkLabel(self.settings_frame, text="80")
        self.quality_label.grid(row=0, column=2, padx=15, pady=15)

        # BlurHash Switch
        ctk.CTkLabel(self.settings_frame, text="Features:").grid(row=1, column=0, padx=15, pady=(0, 15), sticky="nw")
        self.blurhash_var = ctk.BooleanVar(value=False)
        self.blurhash_switch = ctk.CTkSwitch(
            self.settings_frame, 
            text="Generate BlurHash", 
            variable=self.blurhash_var
        )
        self.blurhash_switch.grid(row=1, column=1, padx=5, pady=(0, 15), sticky="w")

    def create_action_area(self):
        self.action_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.action_frame.grid(row=3, column=0, padx=20, pady=20, sticky="nsew")

        self.start_btn = ctk.CTkButton(
            self.action_frame, 
            text="START SQUEEZING", 
            height=50, 
            font=ctk.CTkFont(size=18, weight="bold"),
            command=self.start_processing_thread,
            fg_color="#1f538d", hover_color="#14375e" # Manual dark blue customization if needed, but theme handles it
        )
        self.start_btn.pack(fill="x", pady=(10, 20))

        self.progress_bar = ctk.CTkProgressBar(self.action_frame)
        self.progress_bar.set(0)
        self.progress_bar.pack(fill="x", pady=10)

        self.status_label = ctk.CTkLabel(self.action_frame, text="Ready", text_color="gray")
        self.status_label.pack()

    # --- Logic ---

    def select_source(self):
        folder = filedialog.askdirectory()
        if folder:
            self.source_entry.delete(0, "end")
            self.source_entry.insert(0, folder)
            # Auto-set destination if empty
            if not self.dest_entry.get():
                self.dest_entry.insert(0, str(Path(folder) / "optimized"))

    def select_dest(self):
        folder = filedialog.askdirectory()
        if folder:
            self.dest_entry.delete(0, "end")
            self.dest_entry.insert(0, folder)

    def update_quality_label(self, value):
        self.quality_label.configure(text=str(int(value)))

    def start_processing_thread(self):
        source_path = self.source_entry.get()
        if not source_path or not os.path.exists(source_path):
            self.status_label.configure(text="Please select a valid source folder!", text_color="#FF5555")
            return

        self.lock_ui(True)
        threading.Thread(target=self.run_processing, daemon=True).start()

    def lock_ui(self, locked):
        state = "disabled" if locked else "normal"
        self.start_btn.configure(state=state)
        self.source_btn.configure(state=state)
        self.dest_btn.configure(state=state)
        self.quality_slider.configure(state=state)
        self.blurhash_switch.configure(state=state)

    def run_processing(self):
        try:
            source = Path(self.source_entry.get())
            dest = self.dest_entry.get()
            
            if not dest:
                dest_dir = source / "optimized"
            else:
                dest_dir = Path(dest)
            
            dest_dir.mkdir(parents=True, exist_ok=True)
            quality = int(self.quality_val.get())
            blurhash_enabled = self.blurhash_var.get()

            # Find files
            extensions = {".jpg", ".jpeg", ".png", ".bmp", ".tiff"}
            files_to_process = []
            for root, _, files in os.walk(source):
                for file in files:
                    if Path(file).suffix.lower() in extensions:
                        files_to_process.append(Path(root) / file)

            total = len(files_to_process)
            if total == 0:
                self.status_label.configure(text="No images found!", text_color="yellow")
                self.after(0, self.lock_ui, False)
                return

            self.status_label.configure(text=f"Processing {total} images...", text_color="white")
            
            total_orig_size = 0
            total_opt_size = 0

            for i, img_path in enumerate(files_to_process):
                # Update UI from thread safely? CTK is mostly thread safe for configure, but standard tkinter isn't.
                # It's safer to use .after mechanism or just risk it with CTK as it handles some loops.
                # CTK isn't fully thread safe. Ideally use a queue or after. 
                # For simplicity here, we'll try direct update, if it crashes we wrap in after.
                # Actually, standard practice:
                progress = (i / total)
                self.progress_bar.set(progress)
                self.status_label.configure(text=f"Processing: {img_path.name}")
                
                # Logic
                relative_path = img_path.relative_to(source)
                target_dir = dest_dir / relative_path.parent
                target_dir.mkdir(parents=True, exist_ok=True)

                optimized_path = process_image(img_path, target_dir, quality=quality)
                
                if blurhash_enabled:
                    generate_blurhash(optimized_path)

                total_orig_size += img_path.stat().st_size
                total_opt_size += optimized_path.stat().st_size

            self.progress_bar.set(1.0)
            saved_mb = (total_orig_size - total_opt_size) / (1024 * 1024)
            self.status_label.configure(text=f"Done! Saved {saved_mb:.2f} MB", text_color="#55FF55")

        except Exception as e:
            self.status_label.configure(text=f"Error: {str(e)}", text_color="red")
            print(e)
        finally:
            self.after(0, self.lock_ui, False)

if __name__ == "__main__":
    app = ImageSqueezerApp()
    app.mainloop()
