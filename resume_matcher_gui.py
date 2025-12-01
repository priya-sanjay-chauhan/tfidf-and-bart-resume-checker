import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
import sys
import threading
import queue
from pathlib import Path
import pandas as pd
import webbrowser

# Import the core functionality from the executable version
# We'll embed the core functions here to avoid import issues
import re
import docx
import torch
import numpy as np
from PyPDF2 import PdfReader
from tqdm import tqdm
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
from transformers import BartTokenizer, BartModel, pipeline
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer

# import nltk
import ssl

try:
    _create_unverified_https_context = ssl._create_unverified_context
    ssl._create_default_https_context = _create_unverified_https_context
except:
    pass

# Download required NLTK packages
nltk.download('stopwords')
nltk.download('punkt')
nltk.download('punkt_tab')
nltk.download('wordnet')

class ResumeMatcherGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Resume Matcher")
        self.root.geometry("900x700")
        self.root.configure(bg='#f5f5f5')  # Corporate light gray background
        
        # Initialize variables
        self.resume_dir = tk.StringVar()
        self.output_dir = tk.StringVar(value=os.getcwd())
        self.threshold = tk.DoubleVar(value=30.0)
        self.model_choice = tk.StringVar(value="both")
        
        # Queue for thread communication
        self.result_queue = queue.Queue()
        
        # Initialize NLP components
        self.init_nlp_components()
        
        # Create GUI
        self.create_widgets()
        
        # Start checking for results
        self.root.after(100, self.check_queue)
    
    def init_nlp_components(self):
        """Initialize NLP components"""
        try:
            nltk.download('punkt', quiet=True)
            nltk.download('punkt_tab', quiet=True)
            nltk.download('wordnet', quiet=True)
            nltk.download('stopwords', quiet=True)
            
            self.lemmatizer = WordNetLemmatizer()
            self.stop_words = set(stopwords.words('english'))
            
            # Try to initialize summarizer
            try:
                self.summarizer = pipeline('summarization', model='facebook/bart-large-cnn')
            except Exception:
                self.summarizer = None
                
        except Exception as e:
            messagebox.showwarning("Initialization Warning", 
                                 f"Some NLP components failed to initialize: {e}")
    
    def create_widgets(self):
        """Create the main GUI widgets"""
        # Configure corporate style theme
        style = ttk.Style()
        style.theme_use('clam')
        
        # Corporate color scheme
        corporate_bg = '#ffffff'      # White background
        corporate_accent = '#0078d4'  # Microsoft blue
        corporate_text = '#323130'   # Dark gray text
        corporate_border = '#d1d1d1'  # Light gray borders
        corporate_hover = '#106ebe'   # Darker blue for hover
        
        # Configure corporate styling
        style.configure('Corporate.TFrame', background='#f5f5f5')
        style.configure('Corporate.TLabel', background='#f5f5f5', foreground=corporate_text, font=('Segoe UI', 10))
        style.configure('Corporate.Title.TLabel', background='#f5f5f5', foreground=corporate_text, font=('Segoe UI', 18, 'bold'))
        style.configure('Corporate.Heading.TLabel', background='#f5f5f5', foreground=corporate_text, font=('Segoe UI', 12, 'bold'))
        
        # Configure Corporate TLabelframe
        style.configure('Corporate.TLabelframe', background='#f5f5f5', borderwidth=1, relief='solid')
        style.configure('Corporate.TLabelframe.Label', background='#f5f5f5', foreground=corporate_text, font=('Segoe UI', 11, 'bold'))
        
        # Configure Corporate Primary Button (for main action)
        style.configure('Corporate.Primary.TButton', 
                       background=corporate_accent, 
                       foreground='white',
                       font=('Segoe UI', 11, 'bold'),
                       borderwidth=1,
                       focuscolor='none',
                       padding=(15, 8))
        style.map('Corporate.Primary.TButton',
                 background=[('active', corporate_hover), ('pressed', '#005a9e')])
        
        # Main frame with corporate styling
        main_frame = ttk.Frame(self.root, padding="25", style='Corporate.TFrame')
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Corporate title
        title_label = ttk.Label(main_frame, text="AI Resume Matcher", 
                               style='Corporate.Title.TLabel')
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 25))
        
        # Resume Directory Section
        ttk.Label(main_frame, text="Resume Directory", 
                 style='Corporate.Heading.TLabel').grid(row=1, column=0, sticky=tk.W, pady=(0, 8))
        
        resume_frame = ttk.Frame(main_frame, style='Corporate.TFrame')
        resume_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 20))
        resume_frame.columnconfigure(0, weight=1)
        
        # Configure corporate entry and button styles
        style.configure('Corporate.TEntry', fieldbackground='white', borderwidth=1, relief='solid')
        style.configure('Corporate.TButton', 
                       background=corporate_accent, 
                       foreground='white',
                       font=('Segoe UI', 10), 
                       padding=(12, 6),
                       borderwidth=1,
                       focuscolor='none')
        style.map('Corporate.TButton',
                 background=[('active', corporate_hover), ('pressed', '#005a9e')],
                 foreground=[('active', 'white'), ('!active', 'white')])
        
        ttk.Entry(resume_frame, textvariable=self.resume_dir, width=60, style='Corporate.TEntry').grid(
            row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        ttk.Button(resume_frame, text="Browse", style='Corporate.TButton',
                  command=self.browse_resume_dir).grid(row=0, column=1)
        
        # Job Description Section
        ttk.Label(main_frame, text="Job Description", 
                 style='Corporate.Heading.TLabel').grid(row=3, column=0, sticky=tk.W, pady=(0, 8))
        
        # Job description text area
        job_text_frame = ttk.Frame(main_frame, style='Corporate.TFrame')
        job_text_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 20))
        job_text_frame.columnconfigure(0, weight=1)
        job_text_frame.rowconfigure(0, weight=1)
        
        self.job_text_area = scrolledtext.ScrolledText(
            job_text_frame, height=6, wrap=tk.WORD, font=('Segoe UI', 10),
            bg='white', fg='#323130', relief='solid', borderwidth=1)
        self.job_text_area.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configuration Section
        config_frame = ttk.LabelFrame(main_frame, text="Configuration", padding="20", 
                                     style='Corporate.TLabelframe')
        config_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 20))
        config_frame.columnconfigure(1, weight=1)
        
        # Model selection
        ttk.Label(config_frame, text="Model:", style='Corporate.TLabel').grid(row=0, column=0, sticky=tk.W, padx=(0, 15))
        model_combo = ttk.Combobox(config_frame, textvariable=self.model_choice, 
                                  values=["both", "tfidf", "bart"], state="readonly",
                                  font=('Segoe UI', 10))
        model_combo.grid(row=0, column=1, sticky=tk.W, padx=(0, 30))
        
        # Threshold
        ttk.Label(config_frame, text="Threshold (%):", style='Corporate.TLabel').grid(row=0, column=2, sticky=tk.W, padx=(0, 15))
        threshold_spin = ttk.Spinbox(config_frame, from_=0, to=100, 
                                    textvariable=self.threshold, width=10,
                                    font=('Segoe UI', 10))
        threshold_spin.grid(row=0, column=3, sticky=tk.W)
        
        # Output directory
        ttk.Label(config_frame, text="Output Directory:", style='Corporate.TLabel').grid(row=1, column=0, sticky=tk.W, padx=(0, 15), pady=(15, 0))
        output_frame = ttk.Frame(config_frame, style='Corporate.TFrame')
        output_frame.grid(row=1, column=1, columnspan=3, sticky=(tk.W, tk.E), pady=(15, 0))
        output_frame.columnconfigure(0, weight=1)
        
        ttk.Entry(output_frame, textvariable=self.output_dir, font=('Segoe UI', 10)).grid(
            row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        ttk.Button(output_frame, text="Browse", style='Corporate.TButton',
                  command=self.browse_output_dir).grid(row=0, column=1)
        
        # Progress and Status Section
        progress_frame = ttk.Frame(main_frame, style='Corporate.TFrame')
        progress_frame.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(20, 0))
        progress_frame.columnconfigure(0, weight=1)
        
        self.progress_var = tk.StringVar(value="Ready to process resumes...")
        self.status_label = ttk.Label(progress_frame, textvariable=self.progress_var, 
                                     style='Corporate.TLabel')
        self.status_label.grid(row=0, column=0, sticky=tk.W, pady=(0, 8))
        
        self.progress_bar = ttk.Progressbar(progress_frame, mode='indeterminate')
        self.progress_bar.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 0))
        
        # Buttons
        button_frame = ttk.Frame(main_frame, style='Corporate.TFrame')
        button_frame.grid(row=7, column=0, columnspan=3, pady=(25, 0))
        
        self.run_button = ttk.Button(button_frame, text="Start Matching", 
                                    command=self.start_matching, style='Corporate.Primary.TButton')
        self.run_button.pack(side=tk.LEFT, padx=(0, 15))
        
        self.results_button = ttk.Button(button_frame, text="View Results", 
                                       command=self.view_results, state='disabled',
                                       style='Corporate.TButton')
        self.results_button.pack(side=tk.LEFT, padx=(0, 15))
        
        ttk.Button(button_frame, text="Exit", style='Corporate.TButton',
                  command=self.root.quit).pack(side=tk.LEFT)
        
        # Configure grid weights for resizing
        main_frame.rowconfigure(4, weight=1)
    

    
    def browse_resume_dir(self):
        """Browse for resume directory"""
        directory = filedialog.askdirectory(title="Select Resume Directory")
        if directory:
            self.resume_dir.set(directory)
    

    
    def browse_output_dir(self):
        """Browse for output directory"""
        directory = filedialog.askdirectory(title="Select Output Directory")
        if directory:
            self.output_dir.set(directory)
    
    def validate_inputs(self):
        """Validate user inputs"""
        if not self.resume_dir.get() or not os.path.exists(self.resume_dir.get()):
            messagebox.showerror("Error", "Please select a valid resume directory")
            return False
        
        job_text = self.job_text_area.get("1.0", tk.END).strip()
        if not job_text:
            messagebox.showerror("Error", "Please enter a job description")
            return False
        
        if not os.path.exists(self.output_dir.get()):
            try:
                os.makedirs(self.output_dir.get(), exist_ok=True)
            except Exception as e:
                messagebox.showerror("Error", f"Cannot create output directory: {e}")
                return False
        
        return True
    
    def start_matching(self):
        """Start the resume matching process"""
        if not self.validate_inputs():
            return
        
        # Disable the run button and start progress
        self.run_button.config(state='disabled')
        self.results_button.config(state='disabled')
        self.progress_bar.start()
        self.progress_var.set("Processing resumes...")
        
        # Start processing in a separate thread
        threading.Thread(target=self.process_resumes, daemon=True).start()
    
    def process_resumes(self):
        """Process resumes in a separate thread"""
        try:
            # Get job description from text area
            job_desc = self.job_text_area.get("1.0", tk.END).strip()
            
            # Load resumes
            self.result_queue.put(("status", "Loading resumes..."))
            resumes = self.load_resumes(self.resume_dir.get())
            
            if not resumes:
                self.result_queue.put(("error", "No valid resumes found in the directory"))
                return
            
            self.result_queue.put(("status", f"Loaded {len(resumes)} resumes. Starting analysis..."))
            
            # Process with selected model(s)
            results = {}
            
            if self.model_choice.get() in ['tfidf', 'both']:
                self.result_queue.put(("status", "Running TF-IDF analysis..."))
                results['tfidf'] = self.rank_candidates_tfidf(job_desc, resumes)
            
            if self.model_choice.get() in ['bart', 'both']:
                self.result_queue.put(("status", "Running BART analysis (this may take a while)..."))
                results['bart'] = self.rank_candidates_bart(job_desc, resumes)
            
            # Save results
            self.result_queue.put(("status", "Saving results..."))
            self.save_results(results)
            
            self.result_queue.put(("success", "Analysis completed successfully!"))
            
        except Exception as e:
            self.result_queue.put(("error", f"An error occurred: {str(e)}"))
    
    def check_queue(self):
        """Check for messages from the processing thread"""
        try:
            while True:
                msg_type, message = self.result_queue.get_nowait()
                
                if msg_type == "status":
                    self.progress_var.set(message)
                elif msg_type == "error":
                    self.progress_bar.stop()
                    self.progress_var.set("Error occurred")
                    self.run_button.config(state='normal')
                    messagebox.showerror("Error", message)
                elif msg_type == "success":
                    self.progress_bar.stop()
                    self.progress_var.set(message)
                    self.run_button.config(state='normal')
                    self.results_button.config(state='normal')
                    messagebox.showinfo("Success", message)
                
        except queue.Empty:
            pass
        
        # Schedule next check
        self.root.after(100, self.check_queue)
    
    def view_results(self):
        """Open results window with side-by-side comparison"""
        output_dir = self.output_dir.get()
        tfidf_file = os.path.join(output_dir, 'tfidf_results.csv')
        bart_file = os.path.join(output_dir, 'bart_results.csv')
        
        # Create results window
        results_window = tk.Toplevel(self.root)
        results_window.title("Resume Matching Results")
        results_window.geometry("1400x800")
        results_window.configure(bg='#f5f5f5')
        
        # Main container with padding
        main_container = ttk.Frame(results_window, padding="25", style='Corporate.TFrame')
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Title section
        title_frame = ttk.Frame(main_container, style='Corporate.TFrame')
        title_frame.pack(fill=tk.X, pady=(0, 20))
        
        ttk.Label(title_frame, text="Resume Ranking Results", 
                 style='Corporate.Title.TLabel').pack()
        
        # Check which files exist
        tfidf_exists = os.path.exists(tfidf_file)
        bart_exists = os.path.exists(bart_file)
        
        if not tfidf_exists and not bart_exists:
            ttk.Label(main_container, text="No results found. Please run the analysis first.", 
                     style='Corporate.TLabel').pack(pady=50)
            return
        
        # Create side-by-side layout
        if tfidf_exists and bart_exists:
            self.create_side_by_side_results(main_container, tfidf_file, bart_file)
        elif tfidf_exists:
            self.create_single_result_view(main_container, "TF-IDF Results", tfidf_file)
        elif bart_exists:
            self.create_single_result_view(main_container, "BART Results", bart_file)
        
        # Bottom button frame
        button_frame = ttk.Frame(main_container, style='Corporate.TFrame')
        button_frame.pack(fill=tk.X, pady=(20, 0))
        
        ttk.Button(button_frame, text="Open File Location", style='Corporate.TButton',
                  command=lambda: self.open_file_location(output_dir)).pack(side=tk.LEFT, padx=(0, 15))
        ttk.Button(button_frame, text="Refresh", style='Corporate.TButton',
                  command=lambda: self.refresh_results(results_window)).pack(side=tk.LEFT, padx=(0, 15))
        ttk.Button(button_frame, text="Close", style='Corporate.TButton',
                  command=results_window.destroy).pack(side=tk.RIGHT)
    
    def create_side_by_side_results(self, parent, tfidf_file, bart_file):
        """Create side-by-side comparison view"""
        # Create container frame for fixed split
        container_frame = ttk.Frame(parent, style='Corporate.TFrame')
        container_frame.pack(fill=tk.BOTH, expand=True)
        
        # Configure grid weights for equal distribution
        container_frame.columnconfigure(0, weight=1)
        container_frame.columnconfigure(1, weight=1)
        container_frame.rowconfigure(0, weight=1)
        
        # Left panel - TF-IDF Results
        left_frame = ttk.LabelFrame(container_frame, text="TF-IDF Results", padding="15", 
                                   style='Corporate.TLabelframe')
        left_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))
        
        # Right panel - BART Results  
        right_frame = ttk.LabelFrame(container_frame, text="BART Results", padding="15",
                                    style='Corporate.TLabelframe')
        right_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(5, 0))
        
        # Create result tables
        self.tfidf_tree = self.create_results_table(left_frame, tfidf_file, "tfidf")
        self.bart_tree = self.create_results_table(right_frame, bart_file, "bart")
        
    def create_single_result_view(self, parent, title, file_path):
        """Create single result view when only one model was run"""
        frame = ttk.LabelFrame(parent, text=title, padding="5")
        frame.pack(fill=tk.BOTH, expand=True)
        
        model_type = "tfidf" if "tfidf" in file_path.lower() else "bart"
        self.create_results_table(frame, file_path, model_type)
    
    def create_results_table(self, parent, file_path, model_type):
        """Create a results table with detailed view functionality"""
        # Container frame
        container = ttk.Frame(parent)
        container.pack(fill=tk.BOTH, expand=True)
        
        # Treeview without scrollbars
        tree = ttk.Treeview(container, selectmode="extended")
        tree.pack(fill=tk.BOTH, expand=True)
        
        # Load and display data
        try:
            df = pd.read_csv(file_path)
            
            # Configure columns for better display
            display_columns = ['Name', 'Score (%)', 'Status', 'Skills']
            tree["columns"] = display_columns
            tree["show"] = "headings"
            
            # Configure column properties
            column_widths = {'Name': 150, 'Score (%)': 80, 'Status': 80, 'Skills': 200}
            
            for col in display_columns:
                tree.heading(col, text=col, anchor='w')
                tree.column(col, width=column_widths.get(col, 100), minwidth=50, anchor='w')
            
            # Store full data for detailed view
            tree.full_data = df
            
            # Insert display data with color coding
            for index, row in df.iterrows():
                values = [
                    row['Name'],
                    f"{row['Score (%)']}%",
                    row['Status'],
                    row['Skills'][:50] + "..." if len(str(row['Skills'])) > 50 else row['Skills']
                ]
                
                # Add color tags based on score and status
                tags = []
                if row['Status'] == 'Accepted':
                    tags.append('accepted')
                else:
                    tags.append('rejected')
                
                if row['Score (%)'] >= 70:
                    tags.append('high_score')
                elif row['Score (%)'] >= 50:
                    tags.append('medium_score')
                else:
                    tags.append('low_score')
                
                tree.insert("", tk.END, values=values, tags=tags, iid=index)
            
            # Configure modern tags for color coding
            tree.tag_configure('accepted', background='#d5f4e6', foreground='#27ae60')
            tree.tag_configure('rejected', background='#fadbd8', foreground='#e74c3c')
            tree.tag_configure('high_score', foreground='#27ae60')
            tree.tag_configure('medium_score', foreground='#f39c12')
            tree.tag_configure('low_score', foreground='#e74c3c')
            
            # Bind double-click event for detailed view
            tree.bind("<Double-1>", lambda event: self.show_detailed_view(tree, model_type))
            
            # Add context menu
            self.add_context_menu(tree, model_type)
            
        except Exception as e:
            error_label = ttk.Label(container, text=f"Error loading results: {e}")
            error_label.pack(pady=20)
            return None
        
        return tree
    
    def add_context_menu(self, tree, model_type):
        """Add simple right-click context menu to tree"""
        context_menu = tk.Menu(tree, tearoff=0)
        context_menu.add_command(label="View Details", 
                               command=lambda: self.show_detailed_view(tree, model_type))
        
        def show_context_menu(event):
            try:
                context_menu.tk_popup(event.x_root, event.y_root)
            finally:
                context_menu.grab_release()
        
        tree.bind("<Button-2>", show_context_menu)  # Right-click on macOS
        tree.bind("<Button-3>", show_context_menu)  # Right-click on Windows/Linux
    
    def show_detailed_view(self, tree, model_type):
        """Show simplified detailed view for selected candidate"""
        selection = tree.selection()
        if not selection:
            messagebox.showinfo("Info", "Please select a candidate to view details")
            return
        
        # Get the selected row data
        item_id = selection[0]
        if hasattr(tree, 'full_data'):
            row_data = tree.full_data.iloc[int(item_id)]
        else:
            return
        
        # Create corporate detailed view window
        detail_window = tk.Toplevel(self.root)
        detail_window.title("Candidate Details")
        detail_window.geometry("480x520")
        detail_window.configure(bg='#f5f5f5')
        
        # Main frame with corporate styling
        main_frame = tk.Frame(detail_window, bg='white', padx=25, pady=25, relief='solid', bd=1)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Candidate name with corporate typography
        tk.Label(main_frame, text=row_data['Name'], 
                font=('Segoe UI', 16, 'bold'), bg='white', fg='#323130').pack(anchor='w', pady=(0, 8))
        
        # Score with corporate accent color
        status_color = '#107C10' if row_data['Status'] == 'Accepted' else '#D13438'  # Microsoft green/red
        tk.Label(main_frame, text=f"Score: {row_data['Score (%)']}% • {row_data['Status']}", 
                font=('Segoe UI', 12), bg='white', fg=status_color).pack(anchor='w', pady=(0, 15))
        
        # Contact Information with corporate styling
        tk.Label(main_frame, text="CONTACT", 
                font=('Segoe UI', 10, 'bold'), bg='white', fg='#605E5C').pack(anchor='w', pady=(5, 5))
        tk.Label(main_frame, text=row_data['Email'], 
                font=('Segoe UI', 10), bg='white', fg='#323130').pack(anchor='w', pady=1)
        tk.Label(main_frame, text=row_data['Phone'], 
                font=('Segoe UI', 10), bg='white', fg='#323130').pack(anchor='w', pady=(1, 15))
        
        # Skills with corporate section headers
        tk.Label(main_frame, text="SKILLS", 
                font=('Segoe UI', 10, 'bold'), bg='white', fg='#605E5C').pack(anchor='w', pady=(5, 5))
        tk.Label(main_frame, text=row_data['Skills'], 
                font=('Segoe UI', 10), bg='white', fg='#323130', wraplength=420, justify='left').pack(anchor='w', pady=(0, 15))
        
        # Achievements
        tk.Label(main_frame, text="ACHIEVEMENTS", 
                font=('Segoe UI', 10, 'bold'), bg='white', fg='#605E5C').pack(anchor='w', pady=(5, 5))
        tk.Label(main_frame, text=row_data['Achievements'], 
                font=('Segoe UI', 10), bg='white', fg='#323130', wraplength=420, justify='left').pack(anchor='w', pady=(0, 15))
        
        # Summary
        tk.Label(main_frame, text="SUMMARY", 
                font=('Segoe UI', 10, 'bold'), bg='white', fg='#605E5C').pack(anchor='w', pady=(5, 5))
        tk.Label(main_frame, text=row_data['Summary'], 
                font=('Segoe UI', 10), bg='white', fg='#323130', wraplength=420, justify='left').pack(anchor='w')
    

    
    def refresh_results(self, window):
        """Refresh the results window"""
        window.destroy()
        self.view_results()
    

    
    def open_file_location(self, directory):
        """Open file location in system file manager"""
        try:
            if sys.platform == "win32":
                os.startfile(directory)
            elif sys.platform == "darwin":  # macOS
                os.system(f"open '{directory}'")
            else:  # Linux
                os.system(f"xdg-open '{directory}'")
        except Exception as e:
            messagebox.showerror("Error", f"Cannot open file location: {e}")
    
    # Core processing functions (embedded from the executable version)
    
    SKILL_KEYWORDS = [
        'python', 'java', 'c++', 'sql', 'machine learning', 'deep learning', 'nlp',
        'data analysis', 'data science', 'flask', 'django', 'react', 'aws',
        'azure', 'git', 'docker', 'kubernetes', 'html', 'css', 'javascript'
    ]
    
    ACHIEVEMENT_KEYWORDS = [
        'hackathon', 'webinar', 'conference', 'award', 'certification', 'certificate',
        'achievement', 'competition', 'seminar', 'internship', 'research paper',
        'publication', 'presentation', 'workshop'
    ]
    
    def preprocess_text(self, text):
        """Preprocess text by tokenizing, removing stopwords, and lemmatizing"""
        tokens = word_tokenize(text.lower())
        tokens = [t for t in tokens if t.isalpha() and t not in self.stop_words]
        lemmas = [self.lemmatizer.lemmatize(t) for t in tokens]
        return ' '.join(lemmas)
    
    def extract_text_from_pdf(self, pdf_path):
        """Extract text from PDF file"""
        try:
            reader = PdfReader(pdf_path)
            return ''.join(page.extract_text() or '' for page in reader.pages)
        except Exception as e:
            print(f"Error reading PDF {pdf_path}: {e}")
            return ""
    
    def extract_text_from_docx(self, docx_path):
        """Extract text from DOCX file"""
        try:
            doc = docx.Document(docx_path)
            return '\n'.join([p.text for p in doc.paragraphs])
        except Exception as e:
            print(f"Error reading DOCX {docx_path}: {e}")
            return ""
    
    def extract_email(self, text):
        """Extract email address from text"""
        match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)
        return match.group(0) if match else 'Not Found'
    
    def extract_phone(self, text):
        """Extract phone number from text"""
        match = re.search(r'(\+?\d{1,3}[\s-]?)?\d{10}', text)
        return match.group(0) if match else 'Not Found'
    
    def extract_name(self, text):
        """Extract name from resume text"""
        lines = text.strip().split("\n")
        if lines:
            first_line = lines[0]
            if 3 < len(first_line) < 50:
                return first_line.strip()
        match = re.search(r"[A-Z][a-z]+ [A-Z][a-z]+", text)
        return match.group(0) if match else "Not Found"
    
    def extract_skills(self, text):
        """Extract skills from resume text"""
        found = [s for s in self.SKILL_KEYWORDS if s in text.lower()]
        return list(dict.fromkeys(found))
    
    def extract_achievements(self, text):
        """Extract achievements from resume text"""
        lines = text.split('\n')
        achievements = []
        for line in lines:
            for kw in self.ACHIEVEMENT_KEYWORDS:
                if kw in line.lower():
                    achievements.append(line.strip())
                    break
        return achievements[:5] if achievements else ["None Found"]
    
    def summarize_resume(self, text):
        """Generate summary of resume text using BART"""
        if not self.summarizer:
            return "Summary not available (model not loaded)"
        try:
            return self.summarizer(text[:2000], max_length=80, min_length=30, do_sample=False)[0]['summary_text']
        except Exception as e:
            return "Summary not available"
    
    def load_resumes(self, folder):
        """Load and process all resumes from folder"""
        resumes = []
        resume_files = [f for f in os.listdir(folder) if f.endswith(('.pdf', '.docx'))]
        
        if not resume_files:
            return resumes
        
        for file in resume_files:
            path = os.path.join(folder, file)
            text = self.extract_text_from_pdf(path) if file.endswith('.pdf') else self.extract_text_from_docx(path)
            
            if not text.strip():
                continue
                
            resumes.append({
                'file': file,
                'name': self.extract_name(text),
                'email': self.extract_email(text),
                'phone': self.extract_phone(text),
                'skills': self.extract_skills(text),
                'achievements': self.extract_achievements(text),
                'summary': self.summarize_resume(text),
                'clean_text': self.preprocess_text(text),
                'text': text
            })
        return resumes
    
    def compute_tfidf_similarity(self, text1, text2):
        """Compute TF-IDF cosine similarity between two texts"""
        vectorizer = TfidfVectorizer()
        tfidf_matrix = vectorizer.fit_transform([text1, text2])
        return cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
    
    def rank_candidates_tfidf(self, job_desc, resumes):
        """Rank candidates using TF-IDF similarity"""
        jd_clean = self.preprocess_text(job_desc)
        results = []
        
        for r in resumes:
            score = self.compute_tfidf_similarity(jd_clean, r['clean_text'])
            score_percentage = round(score * 100, 2)
            status = "Accepted" if score_percentage >= self.threshold.get() else "Rejected"
            
            results.append({
                'Name': r['name'],
                'Email': r['email'],
                'Phone': r['phone'],
                'Skills': ', '.join(r['skills']),
                'Achievements': '; '.join(r['achievements']),
                'Summary': r['summary'],
                'Score (%)': score_percentage,
                'Status': status
            })
        
        return pd.DataFrame(results).sort_values(by='Score (%)', ascending=False)
    
    def rank_candidates_bart(self, job_desc, resumes):
        """Rank candidates using BART semantic similarity"""
        try:
            # Initialize BART model
            tokenizer = BartTokenizer.from_pretrained('facebook/bart-large')
            model = BartModel.from_pretrained('facebook/bart-large')
            device = 'cuda' if torch.cuda.is_available() else 'cpu'
            model.to(device)
            model.eval()
            
            # Generate job description embedding
            inputs = tokenizer(job_desc, return_tensors='pt', truncation=True, max_length=512)
            inputs = {k: v.to(device) for k, v in inputs.items()}
            
            with torch.no_grad():
                outputs = model(**inputs)
            jd_emb = outputs.last_hidden_state.mean(dim=1).cpu().numpy()
            
            results = []
            
            for r in resumes:
                # Generate resume embedding
                inputs = tokenizer(r['text'], return_tensors='pt', truncation=True, max_length=512)
                inputs = {k: v.to(device) for k, v in inputs.items()}
                
                with torch.no_grad():
                    outputs = model(**inputs)
                cand_emb = outputs.last_hidden_state.mean(dim=1).cpu().numpy()
                
                # Calculate similarity
                score = float(cosine_similarity(jd_emb, cand_emb)[0][0])
                score_percentage = round(score * 100, 2)
                status = "Accepted" if score_percentage >= self.threshold.get() else "Rejected"
                
                results.append({
                    'Name': r['name'],
                    'Email': r['email'],
                    'Phone': r['phone'],
                    'Skills': ', '.join(r['skills']),
                    'Achievements': '; '.join(r['achievements']),
                    'Summary': r['summary'],
                    'Score (%)': score_percentage,
                    'Status': status
                })
            
            return pd.DataFrame(results).sort_values(by='Score (%)', ascending=False)
            
        except Exception as e:
            raise Exception(f"BART model error: {e}")
    
    def save_results(self, results):
        """Save ranking results to CSV files"""
        output_dir = self.output_dir.get()
        
        if 'tfidf' in results:
            tfidf_path = os.path.join(output_dir, 'tfidf_results.csv')
            results['tfidf'].to_csv(tfidf_path, index=False)
        
        if 'bart' in results:
            bart_path = os.path.join(output_dir, 'bart_results.csv')
            results['bart'].to_csv(bart_path, index=False)


def main():
    """Main function to run the GUI"""
    try:
        root = tk.Tk()
        app = ResumeMatcherGUI(root)
        root.mainloop()
    except Exception as e:
        messagebox.showerror("Startup Error", f"Failed to start application: {e}")


if __name__ == "__main__":
    main()