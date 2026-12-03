# DIGIXAI Chatbot Platform

Four Arabic-first assistants share a Gradio interface and a FastAPI backend. Education and finance follow explicit Python rules. General chat and company Q&A use local models served by Ollama.

| Assistant | What it does | Endpoint | Conversation input |
|---|---|---|---|
| Multiplication tutor | Practices the 5 or 6 times table in order from 1 to 12, offers hints and scores first attempts. | `POST /education/chat` | Return the previous `state` with the next message. |
| Budget assistant | Calculates income, spending, surplus or deficit. Tests a savings goal and recalculates it after an expense change. | `POST /finance/chat` | Return the previous `state`. |
| General chat | Answers in the user's language with Qwen. | `POST /chat` | Return the previous `history`. |
| Ask DIGIXAI | Answers company questions using retrieved passages and cites their document and page. | `POST /rag/chat` | Each question is independent. Include the course or service name in follow-ups. |

The interface handles the conversation data for each tab. Enter or **إرسال** sends a message. **محادثة جديدة** resets the active tab.

## Windows setup

Open PowerShell in the project root (the directory containing `requirements.txt`). Install Python and [Ollama for Windows](https://ollama.com/download/windows). This project was developed with Python 3.13.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
ollama pull qwen3:4b
ollama pull bge-m3
```

Keep the company knowledge file at `data/documents/DIGIXAI_Knowledge_AR.md`. The RAG evaluation questions belong outside that folder.

## Run with a double-click

Double-click **start_chatbots.bat** in the project root. It uses the project's virtual environment, checks the two installed models, starts Ollama if needed, starts or reuses the API, and opens Gradio in your default browser. The launcher checks the API routes before opening the UI. Keep the server windows open while using the app. To stop a server you started, press Ctrl+C in its window.

- Interface: [localhost:7860](http://127.0.0.1:7860)
- Interactive API documentation: [localhost:8000/docs](http://127.0.0.1:8000/docs)
- Ollama service: `http://127.0.0.1:11434`

### Manual development mode

Run these commands in separate terminals from the project root:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

```powershell
.\.venv\Scripts\python.exe demo\gradio_app.py
```

Open the interface URL above. With manual startup, the rule-based assistants can also be used while Ollama is offline.

## How company Q&A works

1. `rag_service.py` reads the Arabic knowledge file and splits it at headings such as `## DX-034`. Each passage retains its ID, title, text and source.
2. `rag_retrieval_service.py` sends titles and passage text to `bge-m3`. It caches their embeddings in the running Python process, embeds the question and ranks the passages. The top three go to the answering service.
3. `rag_qa_service.py` asks `qwen3:4b` for a structured answer using those passages. Python appends the source references. When information is missing, it adds the configured contact number, `07777777777`. For a partial answer it can display both the supported facts and the contact message.

The supplied knowledge base contains 43 passages. Restart the API after editing the Markdown file to refresh the in-memory index. The first search can take longer while Ollama loads the models and embeds the passages.

### Try it in Swagger

Open `POST /rag/chat`, select **Try it out**, and send:

```json
{"message": "كم مدة دورة Power BI وهل فيها مشروع عملي؟"}
```

Look for **15 training hours**, **an applied project**, and passage **DX-034** from **DIGIXAI COMPANY.pdf, pages 7 and 8**. Then ask **How much does the Power BI course cost?** The documents do not list a price. The expected reply is an English availability notice with the contact number. The endpoint returns a JSON object with a `reply` string.

To diagnose a result, run the stages independently:

```powershell
.\.venv\Scripts\python.exe -m app.services.rag_service
.\.venv\Scripts\python.exe -m app.services.rag_retrieval_service
.\.venv\Scripts\python.exe -m app.services.rag_qa_service
```

## Project layout

```text
app/
  main.py
  api/router.py
  api/routes/          education.py, finance.py, chat.py, rag.py
  services/            education_service.py, finance_service.py, llm_service.py
                       rag_service.py, rag_retrieval_service.py, rag_qa_service.py
data/documents/        DIGIXAI_Knowledge_AR.md
demo/                  gradio_app.py
requirements.txt
start_chatbots.bat
README.md
```

## Troubleshooting

- **Missing model**: run the pull command printed by the launcher. Check installed models with `ollama list`.
- **RAG route missing**: open Swagger and check that `/rag/chat` is registered in `app/api/router.py`.
- **Port already occupied**: check the API or UI console. If an older instance of this project is running, stop it and relaunch to load the updated files.
