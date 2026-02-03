import os
import json
import shutil
from pathlib import Path
import random
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading

class YOLODatasetSplitterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("YOLO Dataset Splitter for Dental X-Rays")
        self.root.geometry("800x650")
        self.root.resizable(True, True)
        
        # Variables
        self.source_dir = tk.StringVar()
        self.output_dir = tk.StringVar()
        self.train_ratio = tk.DoubleVar(value=0.7)
        self.val_ratio = tk.DoubleVar(value=0.2)
        self.test_ratio = tk.DoubleVar(value=0.1)
        
        self.setup_ui()
        
    def setup_ui(self):
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="YOLO Dataset Splitter", 
                                font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Source Directory
        ttk.Label(main_frame, text="Source Directory:", 
                  font=('Arial', 10, 'bold')).grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.source_dir, width=50).grid(
            row=1, column=1, sticky=(tk.W, tk.E), padx=5, pady=5)
        ttk.Button(main_frame, text="Browse", command=self.browse_source).grid(
            row=1, column=2, padx=5, pady=5)
        
        # Output Directory
        ttk.Label(main_frame, text="Output Directory:", 
                  font=('Arial', 10, 'bold')).grid(row=2, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.output_dir, width=50).grid(
            row=2, column=1, sticky=(tk.W, tk.E), padx=5, pady=5)
        ttk.Button(main_frame, text="Browse", command=self.browse_output).grid(
            row=2, column=2, padx=5, pady=5)
        
        # Split Ratios Frame
        ratio_frame = ttk.LabelFrame(main_frame, text="Dataset Split Ratios", padding="10")
        ratio_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=20)
        
        # Train Ratio
        ttk.Label(ratio_frame, text="Train:").grid(row=0, column=0, sticky=tk.W, padx=5)
        train_scale = ttk.Scale(ratio_frame, from_=0.1, to=0.9, orient=tk.HORIZONTAL,
                                variable=self.train_ratio, command=self.update_ratios)
        train_scale.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        self.train_label = ttk.Label(ratio_frame, text="70%")
        self.train_label.grid(row=0, column=2, padx=5)
        
        # Validation Ratio
        ttk.Label(ratio_frame, text="Validation:").grid(row=1, column=0, sticky=tk.W, padx=5)
        val_scale = ttk.Scale(ratio_frame, from_=0.05, to=0.5, orient=tk.HORIZONTAL,
                              variable=self.val_ratio, command=self.update_ratios)
        val_scale.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=5)
        self.val_label = ttk.Label(ratio_frame, text="20%")
        self.val_label.grid(row=1, column=2, padx=5)
        
        # Test Ratio
        ttk.Label(ratio_frame, text="Test:").grid(row=2, column=0, sticky=tk.W, padx=5)
        self.test_label = ttk.Label(ratio_frame, text="10%")
        self.test_label.grid(row=2, column=1, sticky=tk.W, padx=5)
        
        ratio_frame.columnconfigure(1, weight=1)
        
        # Progress Bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        # Split Button
        self.split_button = ttk.Button(main_frame, text="Split Dataset", 
                                       command=self.start_split, style='Accent.TButton')
        self.split_button.grid(row=5, column=0, columnspan=3, pady=10)
        
        # Output Log
        ttk.Label(main_frame, text="Output Log:", 
                  font=('Arial', 10, 'bold')).grid(row=6, column=0, sticky=tk.W, pady=(10, 5))
        
        self.log_text = scrolledtext.ScrolledText(main_frame, height=15, width=80, 
                                                   wrap=tk.WORD, state='disabled')
        self.log_text.grid(row=7, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        # Configure text tags for colored output
        self.log_text.tag_config('info', foreground='blue')
        self.log_text.tag_config('success', foreground='green')
        self.log_text.tag_config('error', foreground='red')
        self.log_text.tag_config('warning', foreground='orange')
        
        main_frame.rowconfigure(7, weight=1)
        
    def browse_source(self):
        directory = filedialog.askdirectory(title="Select Source Directory")
        if directory:
            self.source_dir.set(Path(directory))
            # Auto-set output directory
            if not self.output_dir.get():
                parent = Path(directory).parent
                self.output_dir.set(str(parent / "split_datasets"))
    
    def browse_output(self):
        directory = filedialog.askdirectory(title="Select Output Directory")
        if directory:
            self.output_dir.set(directory)
    
    def update_ratios(self, *args):
        # Update labels
        train = round(self.train_ratio.get(),2)
        val = round(self.val_ratio.get(),2)
        test = round(1.0 - train - val , 2)
        
        # Ensure test is not negative
        if test < 0:
            test = 0
            val = 1.0 - train
            self.val_ratio.set(val)
        
        self.test_ratio.set(test)
        
        self.train_label.config(text=f"{int(train * 100)}%")
        self.val_label.config(text=f"{int(val * 100)}%")
        self.test_label.config(text=f"{int(test * 100)}%")
    
    def log(self, message, tag='info'):
        self.log_text.config(state='normal')
        self.log_text.insert(tk.END, message + '\n', tag)
        self.log_text.see(tk.END)
        self.log_text.config(state='disabled')
        self.root.update()
    
    def start_split(self):
        # Validate inputs
        if not self.source_dir.get():
            messagebox.showerror("Error", "Please select a source directory")
            return
        
        if not self.output_dir.get():
            messagebox.showerror("Error", "Please select an output directory")
            return
        
        if not os.path.exists(self.source_dir.get()):
            messagebox.showerror("Error", "Source directory does not exist")
            return
        
        # Disable button and start progress
        self.split_button.config(state='disabled')
        self.progress.start()
        
        # Clear log
        self.log_text.config(state='normal')
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state='disabled')
        
        # Run in thread to avoid freezing UI
        thread = threading.Thread(target=self.run_split)
        thread.start()
    
    def run_split(self):
        try:
            self.log("=" * 60, 'info')
            self.log("Starting dataset split...", 'info')
            self.log("=" * 60, 'info')
            
            self.split_yolo_dataset(
                self.source_dir.get(),
                self.output_dir.get(),
                self.train_ratio.get(),
                self.val_ratio.get(),
                self.test_ratio.get()
            )
            
            self.log("=" * 60, 'success')
            self.log("✓ Dataset split completed successfully!", 'success')
            self.log("=" * 60, 'success')
            
            messagebox.showinfo("Success", "Dataset split completed successfully!")
            
        except Exception as e:
            self.log(f"✗ Error: {str(e)}", 'error')
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
        
        finally:
            self.progress.stop()
            self.split_button.config(state='normal')
    
    def split_yolo_dataset(self, source_dir, output_dir, train_ratio, val_ratio, test_ratio):
        """Main split function"""
        
        # Define paths
        source_dir = Path(source_dir)
        output_dir = Path(output_dir)
        
        images_dir = source_dir / "images"
        labels_dir = source_dir / "labels"
        notes_file = source_dir / "notes.json"
        
        # Validate source structure
        if not images_dir.exists():
            raise Exception(f"Images directory not found: {images_dir}")
        if not labels_dir.exists():
            raise Exception(f"Labels directory not found: {labels_dir}")
        if not notes_file.exists():
            raise Exception(f"notes.json not found: {notes_file}")
        
        # Create output directories
        fdi_dir = output_dir / "fdi_dataset"
        anomalies_dir = output_dir / "anomalies_dataset"
        
        self.log(f"Creating output directories...", 'info')
        for dataset_dir in [fdi_dir, anomalies_dir]:
            for split in ['train', 'valid', 'test']:
                (dataset_dir / split / "images").mkdir(parents=True, exist_ok=True)
                (dataset_dir / split / "labels").mkdir(parents=True, exist_ok=True)
        
        # Load notes.json
        self.log("Loading category mappings...", 'info')
        with open(notes_file, 'r') as f:
            notes = json.load(f)
        
        # Separate categories
        fdi_categories = {}
        anomaly_categories = {}
        
        for cat in notes['categories']:
            cat_name = cat['name']
            cat_id = cat['id']
            
            if cat_name.isdigit() and 11 <= int(cat_name) <= 48:
                fdi_categories[cat_id] = len(fdi_categories)
            else:
                anomaly_categories[cat_id] = len(anomaly_categories)
        
        self.log(f"FDI Categories: {len(fdi_categories)}", 'info')
        self.log(f"Anomaly Categories: {len(anomaly_categories)}", 'info')
        
        # Process label files
        self.log("Processing annotations...", 'info')
        label_files = list(labels_dir.glob("*.txt"))
        
        fdi_images = []
        anomaly_images = []
        
        for i, label_file in enumerate(label_files):
            if i % 50 == 0:
                self.log(f"Processed {i}/{len(label_files)} files...", 'info')
            
            image_name = label_file.stem
            
            # Find corresponding image
            image_file = None
            for ext in ['.jpg', '.jpeg', '.png', '.JPG', '.JPEG', '.PNG']:
                potential_image = images_dir / f"{image_name}{ext}"
                if potential_image.exists():
                    image_file = potential_image
                    break
            
            if not image_file:
                self.log(f"Warning: No image found for {image_name}", 'warning')
                continue
            
            # Read and split annotations
            with open(label_file, 'r') as f:
                lines = f.readlines()
            
            fdi_lines = []
            anomaly_lines = []
            
            for line in lines:
                parts = line.strip().split()
                if not parts:
                    continue
                
                class_id = int(parts[0])
                
                if class_id in fdi_categories:
                    new_line = f"{fdi_categories[class_id]} {' '.join(parts[1:])}\n"
                    fdi_lines.append(new_line)
                
                if class_id in anomaly_categories:
                    new_line = f"{anomaly_categories[class_id]} {' '.join(parts[1:])}\n"
                    anomaly_lines.append(new_line)
            
            if fdi_lines:
                fdi_images.append({
                    'image_file': image_file,
                    'image_name': image_name,
                    'labels': fdi_lines
                })
            
            if anomaly_lines:
                anomaly_images.append({
                    'image_file': image_file,
                    'image_name': image_name,
                    'labels': anomaly_lines
                })
        
        # Split and save datasets
        self.log("Creating train/valid/test splits...", 'info')
        random.seed(42)
        
        self.split_and_save(fdi_images, fdi_dir, "FDI Dataset", train_ratio, val_ratio)
        self.split_and_save(anomaly_images, anomalies_dir, "Anomalies Dataset", train_ratio, val_ratio)
        
        # Create notes.json files
        self.log("Creating metadata files...", 'info')
        
        fdi_notes = {
            "categories": [
                {"id": new_id, "name": next(cat['name'] for cat in notes['categories'] if cat['id'] == old_id)}
                for old_id, new_id in sorted(fdi_categories.items(), key=lambda x: x[1])
            ],
            "info": notes['info']
        }
        
        anomaly_notes = {
            "categories": [
                {"id": new_id, "name": next(cat['name'] for cat in notes['categories'] if cat['id'] == old_id)}
                for old_id, new_id in sorted(anomaly_categories.items(), key=lambda x: x[1])
            ],
            "info": notes['info']
        }
        
        with open(fdi_dir / "notes.json", 'w') as f:
            json.dump(fdi_notes, f, indent=2)
        
        with open(anomalies_dir / "notes.json", 'w') as f:
            json.dump(anomaly_notes, f, indent=2)
        
        # Create data.yaml files
        self.create_yaml_file(fdi_dir, fdi_notes)
        self.create_yaml_file(anomalies_dir, anomaly_notes)
        
        self.log(f"\nOutput saved to: {output_dir}", 'success')
        self.log(f"  → FDI dataset: {fdi_dir}", 'success')
        self.log(f"  → Anomalies dataset: {anomalies_dir}", 'success')
    
    def split_and_save(self, images_list, dataset_dir, dataset_name, train_ratio, val_ratio):
        random.shuffle(images_list)
        total = len(images_list)
        
        train_end = int(total * train_ratio)
        val_end = train_end + int(total * val_ratio)
        
        splits = {
            'train': images_list[:train_end],
            'valid': images_list[train_end:val_end],
            'test': images_list[val_end:]
        }
        
        for split_name, split_images in splits.items():
            for img_data in split_images:
                dest_image = dataset_dir / split_name / "images" / img_data['image_file'].name
                shutil.copy2(img_data['image_file'], dest_image)
                
                dest_label = dataset_dir / split_name / "labels" / f"{img_data['image_name']}.txt"
                with open(dest_label, 'w') as f:
                    f.writelines(img_data['labels'])
        
        self.log(f"\n{dataset_name}:", 'info')
        self.log(f"  Train: {len(splits['train'])} images", 'info')
        self.log(f"  Valid: {len(splits['valid'])} images", 'info')
        self.log(f"  Test: {len(splits['test'])} images", 'info')
        self.log(f"  Total: {total} images", 'info')
    
    def create_yaml_file(self, dataset_dir, notes):
        names_list = [cat['name'] for cat in notes['categories']]
        
        yaml_content = f"""train: ../train/images
        val: ../valid/images
        test: ../test/images
        
        nc: {len(notes['categories'])}
        names: {names_list}
        """
        
        with open(dataset_dir / "data.yaml", 'w') as f:
            f.write(yaml_content)

def main():
    root = tk.Tk()
    YOLODatasetSplitterApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
