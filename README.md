# Chat-with-Data
A GenAI-powered Streamlit application that lets users upload CSV datasets and ask questions in natural language using Google Gemini API. Built with Python and Pandas.
# 💬 Chat with Data – AI-Powered CSV Chatbot

Chat with Data is an AI-powered web application that allows users to interact with their CSV datasets using natural language.

Instead of manually analysing rows and columns, users can simply upload a CSV file and ask questions in plain English. The application uses Google's Gemini API to understand questions, generate data queries, and provide answers based on the uploaded dataset.

## 🚀 Features

- 📂 Upload your own CSV datasets.
- 🤖 Ask questions in natural language.
- 🧠 Google Gemini API integration.
- 📊 Analyse and explore dataset information.
- 💬 Get answers based on actual dataset records.
- 🎨 Interactive and colourful Streamlit interface.
- 🔍 View generated queries for answer verification.

## 🛠️ Technologies Used

- Python
- Streamlit
- Pandas
- Google Gemini API
- Google GenAI SDK

## 📁 Project Structure

```text
Chat-with-Data/
│
├── app.py
├── chat_with_data.py
├── requirements.txt
├── sample_matches.csv
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the project folder

```bash
cd Chat-with-Data
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Gemini API Key

Get your API key from Google AI Studio:

https://aistudio.google.com/apikey

For Windows PowerShell:

```powershell
$env:GEMINI_API_KEY="your_api_key"
```

### 5. Run the application

```bash
python -m streamlit run app.py
```

The application will open in your browser.

## 💡 How It Works

1. Upload a CSV dataset.
2. Enter a question about your data.
3. Gemini AI interprets the question and generates a suitable data query.
4. The application executes the query on the uploaded dataset.
5. Gemini converts the result into a human-readable answer.

## 🧪 Example Questions

- Which team won the most matches?
- Which car model appears most frequently?
- What is the average price?
- Which category has the highest count?
- How many records are in the dataset?

## 🌐 Deployment

This application can be deployed using **Streamlit Community Cloud**.

https://share.streamlit.io/

Configure your `GEMINI_API_KEY` securely using Streamlit Secrets.

## 🔐 Privacy and Security

- Never upload your Gemini API key to GitHub.
- Use Streamlit Secrets for deployment.
- Dataset information and query results may be sent to Google's Gemini API for processing.
- Avoid uploading sensitive or confidential datasets.

## 👩‍💻 Author

**Aparna M K**

GitHub: https://github.com/AparnaMadhu-mk

---

⭐ If you find this project useful, feel free to explore and contribute!

**Built with Python, Streamlit and Generative AI.**
