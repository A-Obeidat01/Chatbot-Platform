import os

import gradio as gr
import requests

API_URL = "http://127.0.0.1:8000"
PLATFORM_NAME = "Obiedat chatbot platform"

CSS = """
body, .gradio-container {
    background: #edf5f5 !important;
}
.gradio-container {
    box-sizing: border-box;
    width: 100% !important;
    max-width: none !important;
    min-height: 100dvh;
    margin: 0 !important;
    padding: clamp(8px, 1.5vw, 24px) !important;
}
.gradio-container > .main,
.gradio-container .wrap.contain {
    width: 100%;
    max-width: none !important;
}
#masthead { border-radius: 20px; overflow: hidden; border: 0; }
.brand {
    direction: rtl;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: clamp(16px, 2.2vh, 28px) clamp(18px, 3vw, 42px);
    gap: 18px;
    color: #fff;
    background: linear-gradient(115deg, #126465 0%, #143847 52%, #112237 100%);
}
.brand h1 { margin: 0; color: #fff; font: 700 clamp(24px, 4vw, 38px)/1.4 Arial, sans-serif; }
.brand p { margin: 4px 0 0; color: #c4deea; font: 16px/1.6 Arial, sans-serif; }
.brand strong {
    color: #86e5d5;
    font: 700 clamp(16px, 3vw, 28px)/1 Arial, sans-serif;
    letter-spacing: .09em;
    direction: ltr;
}
#assistants [role=tablist] { direction: rtl; gap: 4px; overflow-x: auto; }
#assistants [role=tab] { white-space: nowrap; font-weight: 650; }
#assistants [role=tab][aria-selected=true] {
    background: #d8efec !important;
    color: #075e58 !important;
    border-bottom: 3px solid #087c73;
}
.chat-panel {
    background: #ffffff !important;
    border-color: #c8dddc !important;
    height: max(240px, calc(100dvh - 340px)) !important;
}
.composer button.primary {
    background: linear-gradient(110deg, #086960, #08786e) !important;
    color: #ffffff !important;
    border-color: #086960 !important;
}
.composer button.primary:hover {
    background: #075b54 !important;
}
.composer { direction: rtl; align-items: end; }
@media (max-width: 600px) {
    .brand { flex-wrap: wrap; padding: 14px; }
    .chat-panel { height: max(200px, calc(100dvh - 390px)) !important; }
}

#splash {
    position: fixed;
    inset: 0;
    z-index: 99999;
    background:
        linear-gradient(rgba(0,0,0,0.72), rgba(0,0,0,0.82)),
        radial-gradient(ellipse at 0% 110%, #166672 0%, transparent 65%), #112237;
    display: flex;
    align-items: center;
    justify-content: center;
    animation: splashFadeOut 0.9s ease forwards;
    animation-delay: 3.4s;
}

.splash-overlay {
    position: absolute;
    inset: 0;
    background:
        radial-gradient(circle, rgba(134,229,213,0.15) 0%, rgba(0,0,0,0.24) 38%, rgba(0,0,0,0.76) 100%);
}

.splash-content {
    position: relative;
    z-index: 2;
    text-align: center;
    animation: splashZoom 1.4s ease;
}

.splash-title {
    font-size: 66px;
    font-weight: 900;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: white;
    text-shadow:
        0 0 12px rgba(134,229,213,0.55),
        0 0 35px rgba(134,229,213,0.32),
        0 0 90px rgba(134,229,213,0.16);
}

.splash-subtitle {
    margin-top: 10px;
    font-size: 18px;
    color: #c4deea;
    letter-spacing: 1px;
}

.splash-loader {
    width: 220px;
    height: 4px;
    margin: 26px auto 0 auto;
    border-radius: 999px;
    background: rgba(255,255,255,0.10);
    overflow: hidden;
    border: 1px solid rgba(134,229,213,0.18);
}

.splash-loader-bar {
    width: 0%;
    height: 100%;
    background: linear-gradient(90deg, #0e938d, #86e5d5, #ffffff);
    box-shadow: 0 0 22px rgba(134,229,213,0.45);
    animation: splashLoad 2.1s ease forwards;
    animation-delay: 0.35s;
}

@keyframes splashLoad {
    from { width: 0%; }
    to { width: 100%; }
}

@keyframes splashZoom {
    0% {
        opacity: 0;
        transform: scale(0.88) translateY(24px);
        filter: blur(6px);
    }
    100% {
        opacity: 1;
        transform: scale(1) translateY(0);
        filter: blur(0);
    }
}

@keyframes splashFadeOut {
    0% { opacity: 1; visibility: visible; }
    100% { opacity: 0; visibility: hidden; }
}

#main-app {
    opacity: 0;
    transform: translateY(18px);
    animation: appReveal 1s ease forwards;
    animation-delay: 3.6s;
}

@keyframes appReveal {
    0% {
        opacity: 0;
        transform: translateY(18px);
    }
    100% {
        opacity: 1;
        transform: translateY(0);
    }
}


@media (max-width: 900px) {
    .splash-title { font-size: 42px; line-height: 1.15; }
    .splash-subtitle { font-size: 14px; padding: 0 16px; }
}
@media (prefers-reduced-motion: reduce) {
    #splash { display: none; }
    #main-app { animation: none; opacity: 1; transform: none; }
}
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
        return "", [
            *conversation,
            {"role": "user", "content": text},
            {"role": "assistant", "content": reply},
        ], next_memory

    with gr.Tab(title):
        memory = gr.State(None)
        chat = gr.Chatbot(value=initial(), label=title, rtl=True, elem_classes=["chat-panel"])
        with gr.Row(elem_classes=["composer"]):
            entry = gr.Textbox(label="رسالتك", placeholder="اكتب رسالتك هنا…",
                               rtl=True, lines=1, max_lines=1, scale=7)
            send_button = gr.Button("إرسال", variant="primary", scale=1)
        reset = gr.Button("محادثة جديدة", size="sm")
        gr.on(triggers=[entry.submit, send_button.click], fn=send,
              inputs=[entry, chat, memory], outputs=[entry, chat, memory])
        reset.click(lambda: ("", initial(), None), outputs=[entry, chat, memory])


with gr.Blocks(title=PLATFORM_NAME, fill_width=True) as demo:
    gr.HTML(
        f'<div class="splash-overlay"></div><div class="splash-content">'
        f'<div class="splash-title">{PLATFORM_NAME}</div>'
        '<div class="splash-subtitle">Professional Offline AI Experience</div>'
        '<div class="splash-loader"><div class="splash-loader-bar"></div></div></div>',
        elem_id="splash",
    )

    with gr.Column(elem_id="main-app"):
        gr.HTML(
            f'<header class="brand"><div><h1 dir="ltr">{PLATFORM_NAME}</h1>'
            '<p>اختر المساعد وابدأ محادثتك</p></div><strong>DIGIXAI</strong></header>',
            elem_id="masthead",
        )
        with gr.Tabs(elem_id="assistants"):
            for bot in BOTS:
                add_tab(*bot)


if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", server_port=7860,
                inbrowser=os.getenv("CHATBOT_OPEN_BROWSER") == "1",
                theme=gr.themes.Soft(primary_hue="teal", neutral_hue="slate"), css=CSS)
