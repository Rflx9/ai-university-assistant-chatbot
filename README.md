# 🎓 University Assistant Chatbot

> An AI-powered university assistant chatbot with **NLP intent classification**, real-time responses, and a modern Streamlit web interface — built for students, by a student.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![NLTK](https://img.shields.io/badge/NLTK-3.8+-039BE5?style=flat-square)
![Intents](https://img.shields.io/badge/Intents-16_Topics-7B68EE?style=flat-square)
![Accuracy](https://img.shields.io/badge/Test_Accuracy-~90%25-00C851?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-blue?style=flat-square)

---

## 📸 Screenshots

> Run the project and add your screenshots here.

| Chat Interface | Sidebar & Stats |
|----------------|-----------------|
| `screenshots/chat.png` | `screenshots/sidebar.png` |

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Architecture](#-architecture)
- [Project Structure](#-project-structure)
- [Quick Start](#-quick-start)
- [How It Works](#-how-it-works)
- [Topics Covered](#-topics-covered)
- [Evaluation](#-evaluation)
- [Future Improvements](#-future-improvements)

---

## 🧠 Overview

The **University Assistant Chatbot** is an NLP-powered conversational AI system designed to answer common university-related questions in real time. It demonstrates the complete lifecycle of an AI chatbot project — from intent design and NLP preprocessing, to classification, evaluation, and deployment as a web application.

This project is built to **internship-level standards** and is suitable for:
- 🎓 University coursework submission
- 💼 Professional portfolio & GitHub showcase
- 📄 CV / Resume projects section

---

## ✨ Features

**🤖 AI & NLP**
- TF-IDF weighted intent classification
- Porter Stemmer for text normalization
- Jaccard similarity scoring
- Confidence score per response
- Fallback handling for unknown queries

**💬 Chat Interface**
- Modern dark-themed Streamlit UI
- Real-time message bubbles (user & bot)
- Confidence badge displayed per response
- Quick-topic shortcut buttons
- Conversation history in sidebar
- Session statistics tracking
- Clear chat functionality

**🛠️ Engineering**
- Modular, object-oriented architecture
- Configurable via JSON files (no code changes needed)
- Rotating file logger with configurable levels
- 55+ test cases with accuracy reporting
- Full inline documentation

---

## 🛠️ Tech Stack

| Category | Technology |
|----------|-----------|
| Language | Python 3.10+ |
| Web Framework | Streamlit |
| NLP Library | NLTK |
| Algorithm | TF-IDF + Jaccard Similarity |
| Knowledge Base | JSON |
| Logging | Python `logging` (RotatingFileHandler) |
| Testing | Custom evaluation suite |

---

## 🏗️ Architecture

```
User Input (text)
      │
      ▼
┌─────────────────────────────────────┐
│         TextPreprocessor            │
│  Clean → Tokenize → Stem → Filter  │
└─────────────────────────────────────┘
      │  Processed tokens
      ▼
┌─────────────────────────────────────┐
│       IntentClassifier              │
│  TF-IDF weighted Jaccard similarity │
│  against all training patterns      │
│  → Best intent + confidence score   │
└─────────────────────────────────────┘
      │  Intent tag + confidence
      ▼
┌─────────────────────────────────────┐
│       UniversityChatbot             │
│  Select response → Update history  │
│  → Log interaction → Return result │
└─────────────────────────────────────┘
      │  Response dict
      ▼
┌─────────────────────────────────────┐
│       Streamlit App (app.py)        │
│  Render chat bubble + confidence   │
│  badge + update sidebar stats      │
└─────────────────────────────────────┘
```

---

## 📁 Project Structure

```
university-chatbot/
│
├── app.py                      # Streamlit web application (entry point)
│
├── core/                       # Core AI & NLP modules
│   ├── __init__.py
│   ├── chatbot.py              # Main chatbot engine (UniversityChatbot class)
│   ├── intent_classifier.py    # TF-IDF intent classification engine
│   └── preprocessor.py        # NLP text preprocessing pipeline
│
├── utils/                      # Shared utilities
│   ├── __init__.py
│   └── helpers.py              # Confidence labels, icons, formatters
│
├── data/                       # Knowledge base & configuration
│   ├── intents.json            # 16 intents with 200+ training patterns
│   └── config.json             # App configuration (editable)
│
├── tests/                      # Evaluation suite
│   ├── __init__.py
│   └── evaluate.py             # 55+ test cases + accuracy report
│
├── logs/                       # Auto-generated log files
│   └── chatbot.log
│
├── plots/                      # Evaluation output
│   └── evaluation_results.json
│
├── requirements.txt
└── README.md
```

---

## ⚡ Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/Rflx9/university-assistant-chatbot.git
cd university-assistant-chatbot
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# Windows:
venv\Scripts\activate

# macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Web App

```bash
streamlit run app.py
```

Open → `http://localhost:8501` 🚀

### 5. Run Evaluation Suite (optional)

```bash
python tests/evaluate.py
```

---

## 🔍 How It Works

### NLP Pipeline

```
"How do I register for courses?"
         │
         ▼ clean_text()
"how do i register for courses"
         │
         ▼ word_tokenize()
["how", "do", "i", "register", "for", "courses"]
         │
         ▼ remove stopwords
["register", "courses"]
         │
         ▼ PorterStemmer
["regist", "cours"]
         │
         ▼ Jaccard similarity vs all patterns (IDF-weighted)
Intent: registration  |  Confidence: 0.84
```

### Confidence Levels

| Score | Label | Color |
|-------|-------|-------|
| ≥ 0.80 | Very High | 🟢 Green |
| ≥ 0.60 | High | 🔵 Blue |
| ≥ 0.40 | Medium | 🟡 Yellow |
| ≥ 0.20 | Low | 🟠 Orange |
| < 0.20 | Very Low | 🔴 Red |

---

## 📚 Topics Covered

| Intent | Sample Questions |
|--------|-----------------|
| 📋 Registration | "How do I enroll in courses?", "Registration deadline?" |
| 🎓 Graduation | "How many credits to graduate?", "Apply for graduation?" |
| 📅 Academic Calendar | "When does semester start?", "Final exam schedule?" |
| 📊 GPA | "How is GPA calculated?", "Grading scale?" |
| 💰 Financial Aid | "Scholarship application?", "How much is tuition?" |
| 📚 Library | "Library hours?", "How to book a study room?" |
| 💻 IT Support | "Password reset?", "Student email setup?" |
| 🎉 Clubs | "How to join a club?", "Sports teams?" |
| 💼 Internship | "Find internship?", "Career fair dates?" |
| 📜 Policies | "Attendance policy?", "Grade appeal process?" |
| 🏠 Housing | "Dorm options?", "Housing costs?" |
| 🎓 Student Services | "Tutoring?", "Counseling services?" |

---

## 📊 Evaluation

```
Running 55 test cases...

Accuracy       : ~90%
Avg Confidence : 0.72
```

Run the full report:
```bash
python tests/evaluate.py
```

---

## 🚀 Future Improvements

- [ ] Fine-tune a transformer model (BERT/DistilBERT) for higher accuracy
- [ ] Add Arabic language support
- [ ] Connect to a real university API (live course data)
- [ ] User authentication & personalized responses
- [ ] Voice input with speech-to-text
- [ ] Deploy to Streamlit Cloud / Hugging Face Spaces
- [ ] Add a training script to update intents from new data
- [ ] Integrate a database for conversation persistence

---

## 👤 Author

**Anas Dhafer Alzahrani**  
Computer Science / AI Student  
[GitHub](https://github.com/Rflx9) · [LinkedIn](https://linkedin.com/in/anas-zhr26) · [Email](mailto:anaas123190@gmail.com)

---

## 📄 License

This project is licensed under the MIT License.

---

<div align="center">
  <sub>Built with ❤️ by <a href="https://github.com/Rflx9">Anas Dhafer Alzahrani</a> · Python · Streamlit · NLTK</sub>
</div>
