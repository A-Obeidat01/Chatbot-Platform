# DIGIXAI Chatbot Platform

A Python project with four assistants in one Arabic-first Gradio interface. Each tab calls a dedicated FastAPI endpoint. The multiplication tutor and budget assistant use Python rules. General Chat and Ask DIGIXAI use local models served by Ollama.

## Assistants and API routes

| Assistant | What it does | Endpoint | Follow-up input |
| --- | --- | --- | --- |
| Multiplication Tutor | Practices the 5 or 6 times table in order from 1 to 12, gives hints after incorrect answers, and reports a final score based on first attempts. | `POST /education/chat` | Send the previous response's `state`. |
| Budget Assistant | Totals monthly expenses, calculates a surplus or deficit, and shows how changing an expense affects a savings goal. | `POST /finance/chat` | Send the previous response's `state`. |
| General Chat | Uses Qwen to answer in the user's language and uses previous messages for context. | `POST /chat` | Send the previous response's `history`. |
| Ask DIGIXAI | Answers company questions using retrieved passages and cites the source document and page. | `POST /rag/chat` | Each question is independent. Repeat the course or service name in follow-ups. |

Gradio manages conversation data separately for each tab during the session. Press Enter or click **إرسال** (Send) to submit a message. Click **محادثة جديدة** (New conversation) to reset the active tab.

## Windows setup

1. Install Python. The project was developed with Python 3.13.
2. Open PowerShell in the project root, where `requirements.txt` is located. Create a virtual environment and install the dependencies.

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

3. Install and start [Ollama for Windows](https://ollama.com/download/windows). Download both models once.

   ```powershell
   ollama pull qwen3:4b
   ollama pull bge-m3
   ```

   | Model | Role |
   | --- | --- |
   | `qwen3:4b` | Generates replies for General Chat and Ask DIGIXAI. |
   | `bge-m3` | Embeds knowledge passages and questions for Ask DIGIXAI. |

4. Keep the company knowledge base at `data/documents/DIGIXAI_Knowledge_AR.md`. Store RAG evaluation questions outside `data/documents/`.

## Run the platform

### Double-click launcher

Double-click `start_chatbots.bat` in the project root. The launcher uses the virtual environment, checks the two model installations, starts Ollama if needed, and starts or reuses FastAPI. It checks the API routes before opening Gradio in your default browser. Keep the server windows open during use. Press Ctrl+C in a server window to stop the server you started.

### Manual development mode

Open two PowerShell windows in the project root. Start FastAPI in the first.

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Start Gradio in the second.

```powershell
.\.venv\Scripts\python.exe demo\gradio_app.py
```

With manual startup, the Multiplication Tutor and Budget Assistant can run while Ollama is offline.

| Service | Default address |
| --- | --- |
| Gradio interface | [http://127.0.0.1:7860](http://127.0.0.1:7860) |
| FastAPI Swagger UI | [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) |
| Ollama service | `http://127.0.0.1:11434` |

## Try the assistants

### Multiplication Tutor

Choose `5`. Answer `4` when asked `5 × 1` to see a hint. Then answer `5` to advance to `5 × 2`. Continue through `5 × 12` to see your score. Start a new conversation to practice the 6 times table.

### Budget Assistant

Enter a monthly income of **600 JOD** and expenses of **200, 150, 70, 80, and 30 JOD** in the order prompted. Total spending is **530 JOD**, leaving a monthly surplus of **70 JOD**. Set a savings goal of **600 JOD in six months**, which requires **100 JOD per month**. Change the outings expense from **80 JOD** to **50 JOD**. Total spending drops to **500 JOD** and the surplus reaches **100 JOD** per month.

### General Chat

Send “اسمي عبدالرحمن” (“My name is Abdulrahman”), then “شو اسمي؟” (“What is my name?”) in the same tab. The second reply should use the name supplied in the first turn.

### Ask DIGIXAI

Ask “كم مدة دورة Power BI وهل فيها مشروع عملي؟” (“How long is the Power BI course, and does it include a practical project?”). The expected reply mentions **15 training hours** and **an applied project** and cites **DX-034** from **DIGIXAI COMPANY.pdf, pages 7 and 8**.

Then ask “How much does the Power BI course cost?” The supplied knowledge base has no listed price. The expected reply is an English availability notice with the configured contact number `07777777777`.

## Try the API in Swagger

Open [Swagger UI](http://127.0.0.1:8000/docs), expand the endpoint, select **Try it out**, edit the request body, and select **Execute**.

### General Chat request

Use `POST /chat`.

```json
{
  "message": "شو يعني API؟ جاوبني بجملة واحدة.",
  "history": []
}
```

The response contains `reply` and `history`. For the next turn, send the latest returned `history` with your new message.

For the education and finance endpoints, use the initial request schema in Swagger and send the latest returned `state` with each subsequent message.

### Ask DIGIXAI request

Use `POST /rag/chat`.

```json
{
  "message": "كم مدة دورة Power BI وهل فيها مشروع عملي؟"
}
```

The endpoint returns a JSON object containing a `reply` string. The reply includes source references when the answer draws on supporting passages.

## How company Q&A works

1. `rag_service.py` reads the Arabic knowledge file and splits it at headings such as `## DX-034`. Each passage retains its ID, title, text, and source.
2. `rag_retrieval_service.py` sends passage titles and text to `bge-m3` and caches the resulting embeddings in the running API process. It embeds each question, ranks the passages, and sends the top three to the answering service.
3. `rag_qa_service.py` asks `qwen3:4b` for a structured answer using the retrieved passages. Python appends the source references. When information is missing, it adds the configured contact message. A partial answer can include both the supported facts and the contact message.

The supplied knowledge base contains **43 passages**. Restart FastAPI after editing the Markdown file to refresh the in-memory index. The first query can take longer while Ollama loads the models and embeds the passages.

Run the stages separately from the project root to diagnose a result. Keep Ollama running for retrieval and answering.

```powershell
.\.venv\Scripts\python.exe -m app.services.rag_service
.\.venv\Scripts\python.exe -m app.services.rag_retrieval_service
.\.venv\Scripts\python.exe -m app.services.rag_qa_service
```

## Project layout

```text
chatbot-platform/
├── app/
│   ├── main.py
│   ├── api/
│   │   ├── router.py
│   │   └── routes/
│   │       ├── education.py
│   │       ├── finance.py
│   │       ├── chat.py
│   │       └── rag.py
│   └── services/
│       ├── education_service.py
│       ├── finance_service.py
│       ├── llm_service.py
│       ├── rag_service.py
│       ├── rag_retrieval_service.py
│       └── rag_qa_service.py
├── data/
│   └── documents/
│       └── DIGIXAI_Knowledge_AR.md
├── demo/
│   └── gradio_app.py
├── requirements.txt
├── start_chatbots.bat
└── README.md
```

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| The launcher reports a missing model | Run `ollama list` and use the matching `ollama pull` command from Windows setup. |
| General Chat or Ask DIGIXAI cannot reach Ollama | Start Ollama and check the service on port `11434`. |
| Gradio cannot reach FastAPI | Check the API terminal and open Swagger to confirm FastAPI is running. |
| `/rag/chat` is missing from Swagger | Check its registration in `app/api/router.py`. If an older API process is running, stop it and restart from the current project root. |
| A port is already in use | Check the server console for the port. If an older instance of this project is using it, stop that instance and relaunch. |
| Company Q&A returns old information | Verify the knowledge file path and restart FastAPI to refresh the index. |
| A Swagger follow-up loses context | Pass the latest `state` or `history` for the relevant endpoint. In Ask DIGIXAI, repeat the subject in each question. |
