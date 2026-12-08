# 📓 MyNotebook AI

A free, NotebookLM-style app. Upload your documents or web links, then chat with them and generate summaries, study guides, FAQs, quizzes and outlines. Every answer is based only on your sources and cites them (e.g. `[Source 1]`).

Built for an AI course assignment.

## Features
- Upload PDF, DOCX, TXT and Markdown files
- Add web pages by URL
- Chat with your sources, with citations
- One-click study tools: Summary, Study Guide, FAQ, Quiz, Outline
- Download generated notes as a `.md` file
- 100% free: Gemini API free tier + Streamlit Community Cloud

## Tech Stack
- **Python**
- **Streamlit**: web interface
- **Google Gemini API** (`google-genai`): the AI model
- **pypdf, python-docx, BeautifulSoup**: reading PDFs, Word files and web pages

## Project Structure
```
├── app.py             # Streamlit user interface
├── code.py            # Backend: reads sources, calls Gemini
├── requirements.txt   # Python libraries
└── README.md          # This file
```

## How It Works
1. Text is extracted from each uploaded file or web page.
2. All sources are combined into one labelled block (`[Source 1: name]`, ...).
3. The block is sent to Gemini with an instruction to answer only from the sources and cite them.
4. Gemini's large context window means no vector database is needed.

Possible future upgrade: split text into chunks and use embeddings with a vector database (RAG) for very large collections of documents.

## Run Locally
1. Get a free API key at https://aistudio.google.com/apikey
2. Install and run:
```bash
pip install -r requirements.txt
mkdir .streamlit
echo 'GEMINI_API_KEY = "your-key-here"' > .streamlit/secrets.toml
streamlit run app.py
```
You can also skip `secrets.toml` and paste the key into the app's sidebar.

## Deploy Free on Streamlit Community Cloud
1. Push these files to a public GitHub repository.
2. Go to https://share.streamlit.io and sign in with GitHub.
3. Click **Create app**, select your repo, branch `main`, main file `app.py`.
4. Open **Advanced settings → Secrets** and add:
   ```
   GEMINI_API_KEY = "your-key-here"
   ```
5. Click **Deploy**.

## Notes
- Never commit your real API key to GitHub.
- The free Gemini tier has daily limits. If you get an error, wait and retry.
- If the default model `gemini-2.5-flash` is retired, change it in the sidebar's Model box.
- The file is named `code.py`, which clashes with Python's built-in `code` module, so `app.py` loads it by file path.

## Author
Your Name, Your Class / Roll No.
