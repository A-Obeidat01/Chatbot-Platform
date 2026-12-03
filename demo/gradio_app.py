import os

import gradio as gr
import requests

API_URL = "http://127.0.0.1:8000"

CSS = """
.gradio-container { max-width: 1060px !important; margin: auto; padding: 20px !important; }
#masthead { border-radius: 20px; overflow: hidden; border: 0; }
.brand { direction: rtl; display: flex; align-items: center; justify-content: space-between;
  padding: clamp(22px, 4vw, 42px); gap: 18px; color: #fff;
  background: radial-gradient(ellipse at 0% 110%, #166672 0%, transparent 55%), #112237; }
.brand h1 { margin: 0; color: #fff; font: 700 clamp(24px,4vw,38px)/1.4 Arial,sans-serif; }
.brand p { margin: 4px 0 0; color: #c4deea; font: 16px/1.6 Arial,sans-serif; }
.brand strong { color: #86e5d5; font: 700 clamp(16px,3vw,28px)/1 Arial,sans-serif;
  letter-spacing: .09em; direction: ltr; }
#assistants [role=tablist] { direction: rtl; gap: 4px; overflow-x: auto; }
#assistants [role=tab] { white-space: nowrap; font-weight: 650; }
#assistants [role=tab][aria-selected=true] { border-bottom: 3px solid #0e938d; }
.composer { direction: rtl; align-items: end; }
@media(max-width:600px) { .gradio-container { padding: 8px !important; }
  .brand { padding: 18px; } }
"""

BOTS = [
    ("مدرّب الضرب", "/education/chat", "state", "أي جدول بدك تتدرّب عليه؟ اختار ٥ أو ٦."),
    ("مساعد الميزانية", "/finance/chat", "state", "كم دخلك الشهري بالدينار؟"),
    ("الشات العادي", "/chat", "history", "أهلًا! شو حاب تسأل؟"),
    ("اسأل DIGIXAI", "/rag/chat", None, "اسألني عن خدمات DIGIXAI أو دوراتها. اذكر اسم الدورة في أسئلة المتابعة."),
]


def add_tab(title, endpoint, memory_key, greeting):
    def initial():
        return [{"role": "assistant", "content": greeting}]

    def send(text, conversation, memory):
        text = text.strip()
        if not text:
            return "", conversation, memory
        payload = {"message": text}
        if memory_key and memory is not None:
            payload[memory_key] = memory
        try:
            response = requests.post(API_URL + endpoint, json=payload, timeout=(5, 420))
            response.raise_for_status()
            data = response.json()
            reply = data["reply"]
            next_memory = data[memory_key] if memory_key else None
        except requests.Timeout as exc:
            raise gr.Error("تأخر الرد. جرّب مرة ثانية.") from exc
        except requests.ConnectionError as exc:
            raise gr.Error("تعذّر الاتصال بخادم المنصة. تأكد أن FastAPI يعمل.") from exc
        except requests.HTTPError as exc:
            raise gr.Error(f"تعذّر إكمال الطلب ({response.status_code}). راجع نافذة الخادم.") from exc
        except (KeyError, ValueError) as exc:
            raise gr.Error("استلمت الواجهة رداً غير مكتمل من الخادم.") from exc
        return "", [*conversation, {"role": "user", "content": text},
                    {"role": "assistant", "content": reply}], next_memory

    with gr.Tab(title):
        memory = gr.State(None)
        chat = gr.Chatbot(value=initial(), label=title, rtl=True, height=390)
        with gr.Row(elem_classes=["composer"]):
            entry = gr.Textbox(label="رسالتك", placeholder="اكتب رسالتك هنا…",
                               rtl=True, lines=1, max_lines=1, scale=7)
            send_button = gr.Button("إرسال", variant="primary", scale=1)
        reset = gr.Button("محادثة جديدة", size="sm")
        gr.on(triggers=[entry.submit, send_button.click], fn=send,
              inputs=[entry, chat, memory], outputs=[entry, chat, memory])
        reset.click(lambda: ("", initial(), None), outputs=[entry, chat, memory])


with gr.Blocks(title="DIGIXAI | منصة المحادثة") as demo:
    gr.HTML('<header class="brand"><div><h1>منصة المحادثة</h1>'
            '<p>اختر المساعد وابدأ محادثتك</p></div><strong>DIGIXAI</strong></header>',
            elem_id="masthead")
    with gr.Tabs(elem_id="assistants"):
        for bot in BOTS:
            add_tab(*bot)


if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", server_port=7860,
                inbrowser=os.getenv("CHATBOT_OPEN_BROWSER") == "1",
                theme=gr.themes.Soft(primary_hue="teal", neutral_hue="slate"), css=CSS)
