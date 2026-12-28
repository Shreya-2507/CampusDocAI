# CampusDoc AI

A locally running, document-based AI question-answering assistant built using Retrieval-Augmented Generation (RAG).

CampusDoc AI helps users find information in an AI and Data Science university curriculum by asking questions in natural language. It retrieves relevant passages from the PDF, generates an answer using a locally running language model, and displays document page references.

## 1. Project Overview

Universities maintain large academic documents containing course structures, credit requirements, subject details, and learning outcomes. Finding specific information manually can take time.

CampusDoc AI makes this information easier to access through a question-and-answer interface.

### Main Features

- Ask questions about the university curriculum in natural language.
- Retrieve relevant passages using semantic and keyword-based hybrid search.
- Generate answers using a locally running language model.
- Display document source and page references.
- Refuse questions when the required information is not found in the document.
- Use a Streamlit web interface.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| Language model | Qwen3 1.7B |
| Local model runtime | Ollama |
| Embedding model | sentence-transformers/all-MiniLM-L6-v2 |
| PDF processing | PyMuPDF |
| Vector operations | NumPy |
| Backend communication | Requests |
| User interface | Streamlit |
| Retrieval approach | Semantic and keyword-based hybrid retrieval |

Qwen3 1.7B has fewer than 4 billion parameters and runs locally through Ollama. No paid LLM API is required.

## 3. How It Works

The project follows a Retrieval-Augmented Generation (RAG) workflow:

1. Extract text and page information from the curriculum PDF.
2. Divide the extracted text into smaller chunks.
3. Convert the chunks into numerical embeddings.
4. Retrieve relevant passages for a user's question.
5. Send the retrieved context to the local Qwen3 model.
6. Display the generated answer with its document source and page reference.

The assistant is designed to answer using the provided document rather than general internet knowledge.

## 4. Project Structure

```text
CampusDocAI/
│
├── documents/
│   └── university_curriculum.pdf
│
├── app.py
├── chunker.py
├── embedder.py
├── retriever.py
├── qa.py
├── pdf_reader.py
├── inspect_pages.py
│
├── chunks.json
├── embeddings.npy
├── embedding_metadata.json
│
├── evaluation_questions.csv
├── evaluate.py
├── evaluate_after.py
├── baseline_results.csv
├── after_results.csv
├── after_results_old_questions.csv
├── after_results_updated.csv
│
├── PART_B_EVALUATION.md
├── Part_C_University_Scoring.csv
├── page_outline.txt
├── requirements.txt
└── README.md


## 5. Requirements

- Python 3.10 or later
- Ollama
- Qwen3 1.7B model
- Internet connection for initial package and model downloads
- Sufficient RAM to run the local model

Developed and tested on Ubuntu Linux.

## 6. Installation and Setup

### Step 1: Clone the repository

```bash
git clone https://github.com/Shreya-2507/CampusDocAI.git
cd CampusDocAI



eof

### Step 2: Create a virtual environment

python3 -m venv venv
source venv/bin/activate

### Step 3: Install dependencies

pip install -r requirements.txt

### Step 4: Download the local model

ollama pull qwen3:1.7b

### Step 5: Start the application

streamlit run app.py

Open http://localhost:8501 in your browser.

## 7. Document Used

The knowledge source is the public 157-page AICTE Model Curriculum for the Undergraduate Degree Course in Computer Science and Engineering (Artificial Intelligence and Data Science), 2021.

The PDF is stored in documents/university_curriculum.pdf.

## 8. Evaluation

The system was evaluated using 25 questions:
- 10 easy questions
- 10 hard questions
- 5 unanswerable questions

Evaluation includes answer correctness, response time, memory usage, and unsupported-answer behaviour.

Detailed findings are available in PART_B_EVALUATION.md.

## 9. Limitations

- The current version works with one curriculum PDF.
- Answer quality depends on document extraction and retrieval.
- A small local language model may misunderstand complex questions.
- Response speed depends on available hardware.
- The assistant does not verify information against live university websites.

## 10. Future Improvements

- Support multiple university documents.
- Improve retrieval and answer accuracy.
- Add document upload functionality.
- Support additional academic file formats.
- Expand evaluation coverage.

## 11. Project Goal

CampusDoc AI demonstrates how a small open-source language model and document retrieval can build a practical AI assistant that runs locally and provides source-based answers.

