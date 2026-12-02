
# 🤖 AI Chatbot with RAG & Live Web Search

An intelligent AI-powered chatbot that combines **Retrieval-Augmented Generation (RAG)**, document-based question answering, and real-time web search to provide accurate, context-aware responses.

Powered by **Groq LLM** for fast AI inference and **Tavily** for live web search, this chatbot allows users to interact with their own documents (PDF/TXT) and retrieve up-to-date information from the internet.

## ✨ Features

- 🤖 **AI Chatbot** – Conversational AI powered by Groq LLM.
- 📚 **RAG (Retrieval-Augmented Generation)** – Generate context-aware answers using uploaded documents.
- 📄 **PDF & TXT Support** – Upload PDF and text files to ask questions about their content.
- 🔍 **Live Web Search** – Retrieve real-time information using the Tavily Search API.
- 🧠 **Context-Aware Responses** – Uses relevant document content to improve answer accuracy.
- ⚡ **Fast Inference** – Leverages Groq for low-latency LLM responses.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| Groq | LLM inference |
| RAG | Document-based question answering |
| Tavily | Live web search |
| PDF / TXT | Document processing |

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-username/your-repository.git
cd your-repository
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate the environment:

**Windows**
```bash
venv\Scripts\activate
```

**Linux / macOS**
```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the root directory:

```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Get your API keys:

- [Groq API](https://console.groq.com/keys)
- [Tavily API](https://app.tavily.com/)

### 5. Run the application

```bash
python app.py
```

*Replace `app.py` with your actual application entry point if different.*

## 🚀 How It Works

1. **Upload Documents:** Upload PDF or TXT files.
2. **Document Processing:** The application extracts and processes document content.
3. **Retrieval:** RAG retrieves relevant information based on the user's question.
4. **AI Generation:** Groq LLM generates answers using the retrieved context.
5. **Web Search:** Tavily searches the internet when live information is needed.
6. **Response:** The chatbot returns an informative response.

## 📂 Project Structure

```text
project/
│
├── app.py
├── requirements.txt
├── .env
├── .gitignore
│
├── data/
│   └── uploaded_documents/
│
├── utils/
│   ├── document_loader.py
│   ├── rag_pipeline.py
│   └── web_search.py
│
└── README.md
```

*The structure above is an example. Adjust it according to your actual project.*

## 🔐 Environment Variables

| Variable | Description |
|---|---|
| `GROQ_API_KEY` | API key for Groq LLM |
| `TAVILY_API_KEY` | API key for Tavily web search |

**Important:** Never expose your API keys or commit your `.env` file to GitHub.

## 🔮 Future Improvements

- Conversation history and memory.
- Support for additional document formats.
- Source citations for generated answers.
- Improved document retrieval and ranking.
- Multi-document comparison.
- User authentication and chat history.

## 🤝 Contributing

Contributions, issues, and feature requests are welcome!

1. Fork the repository.
2. Create a new branch.
3. Commit your changes.
4. Push your branch.
5. Open a Pull Request.

## 📄 License

This project is licensed under the MIT License. See the `LICENSE` file for details.

---

<p align="center">
  Built with ❤️ using Groq, RAG, and Tavily.
</p>
