**<h1>⭐ Resume Matcher GUI</h1>**

**<h2>📌 Overview</h2>**

This project is a Resume Matching Application built using:

	•	Python
	•	Tkinter (GUI)
	•	NLTK (text preprocessing)
	•	Sentence Transformers (BERT embeddings)
	•	PyMuPDF (fitz) for PDF extraction
	•	os, shutil, re for system operations

The tool compares a job description with multiple resume files and displays:

	•	Matching percentage
	•	Resume content preview
	•	Score explanation
	•	Matched keywords
	•	Sorted match results
  
  
It also provides:

	•	A graphical interface
	•	File selection dialogs
	•	A reset option
	•	Pretty result formatting

⸻

<br>**<h2>📁 Project Features:</h2>**</br>

✔ GUI built using Tkinter

User-friendly interface to upload resumes and job description files.

✔ Extracts resume text (PDF / DOCX / TXT)

Uses PyMuPDF for PDFs and UTF-8 decoding for text files.

✔ NLP preprocessing
	•	Tokenization
	•	Stopword removal
	•	Lemmatization

✔ Sentence-BERT matching

Converts text into numerical vectors and computes similarity score.

✔ Detailed output
	•	Matched keywords
	•	Missing keywords
	•	Score explanation
	•	Numeric similarity value

✔ Table of results

Sorted by best match.

⸻

<br>**<h2>📦 Required Python Packages</h2>**</br>

Install these packages before running the program:
pip install tkinter

pip install nltk

pip install sentence-transformers

pip install numpy

pip install scikit-learn

pip install PyMuPDF

pip install python-docx

pip install pandas

<br>**<h2>🔧 Required NLTK Downloads</h2>**</br>

Your code uses:

	•	stopwords
	•	punkt
	•	punkt_tab
	•	wordnet
	•	omw-1.4

Add this at the TOP of your script:

import nltk
nltk.download('punkt')

nltk.download('punkt_tab')

nltk.download('stopwords')

nltk.download('wordnet')

nltk.download('omw-1.4')

If Mac shows SSL errors, install certificates:
/Applications/Python\ 3.11/Install\ Certificates.command

<br>**<h2>🗂 Project Structure (Recommended):</h2>**</br>

ResumeMatcher/

│── resume_matcher_gui.py

│── README.md

│── resumes/            ← put all your resumes here

│── job_description.txt ← optional

│── results/            ← output files (optional)

➡ Yes, you must create a folder “resumes”
Your code expects a folder to store or load multiple resumes.

⸻

<br>**<h2>▶️ How to Run This Project</h2>**</br>

**Step 1: Install Python 3.9+**

Download from: https://www.python.org/downloads/

**Step 2: Install Required Packages**

Run in Terminal / CMD:
pip install nltk sentence-transformers pandas numpy scikit-learn python-docx PyMuPDF

**Step 3: Download NLTK Data**

Run:
pip install nltk

if this shows error then run the below code inside python shell:
import nltk
nltk.download('stopwords')

nltk.download('punkt')

nltk.download('punkt_tab')

nltk.download('wordnet')

nltk.download('omw-1.4')

Exit with CTRL + D.

**Step 4: Create folder for resumes**

Inside project directory:
mkdir resumes

Place all your PDF / DOCX resumes inside this folder.  

**Step 5: Run the GUI**

Run:
python resume_matcher_gui.py
GUI will open.

<br>**<h2>🖥 How to Use the Application</h2>**</br>

**1. Select Resume Files**

Click “Select Resume Folder” → choose the resumes/ folder.


**2. Select Job Description**

Click “Upload Job Description” → select PDF/DOCX/TXT.


**3. Click “Process”**

The system will:

	•	Extract text
	•	Preprocess it
	•	Generate embeddings
	•	Compute similarity
	•	Show sorted results

**4. View Results**

You will see:

	•	Match percentage
	•	Keyword matches
	•	Resume filename
	•	Explanation

⸻

<br>**<h2>🧠 How Matching Works</h2>**</br>

**1. Preprocessing**

The text is cleaned using:

	•	Lowercasing
	•	Removing punctuation
	•	Stopword removal
	•	Lemmatization

**2. Embedding**

Uses:
sentence-transformers/all-MiniLM-L6-v2

to convert text into vectors.

**3. Similarity**

Cosine similarity is applied:
score = cosine_similarity(resume_vector, jd_vector)

Score is scaled into a percentage.

<br>**<h2>📝 Output Example:</h2>**</br>

**Initial window:**

<img width="899" height="728" alt="Screenshot 2025-12-02 at 12 23 20 AM" src="https://github.com/user-attachments/assets/cc529180-7421-42ee-8be4-c1fc17394250" />



**Output window:**


<img width="1397" height="827" alt="Screenshot 2025-12-02 at 12 22 23 AM" src="https://github.com/user-attachments/assets/b3084c44-1fe4-4cc7-a253-c46945a019ca" />
<img width="1397" height="827" alt="Screenshot 2025-12-02 at 12 22 48 AM" src="https://github.com/user-attachments/assets/5b21d65a-1cd8-43f4-9d40-20a67284ef7e" />
<img width="1397" height="827" alt="Screenshot 2025-12-02 at 12 23 02 AM" src="https://github.com/user-attachments/assets/72ce0a92-36ba-458a-9438-11619953cb6b" />



<br>**<h2>🛠 Troubleshooting</h2>**</br>

❌ NLTK stopwords error

Fix:
nltk.download('stopwords')

❌ SSL certificate error (Mac)

Run:
/Applications/Python\ 3.11/Install\ Certificates.command

❌ “fitz not found”

Install:
pip install PyMuPDF

<br>**<h2>⭐ Conclusion</h2>**</br>

This project helps automate resume screening using:

	•	NLP
	•	Deep learning embeddings
	•	GUI interface
