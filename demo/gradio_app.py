import gradio as gr
import requests


API_URL = "http://127.0.0.1:8000"


def add_chat_tab(title, endpoint, memory_key, greeting):
    def start_chat():
        return [{"role": "assistant", "content": greeting}]

    def send(message, conversation, memory):
        message = message.strip()
        if not message:
            return "", conversation, memory

        payload = {"message": message}
        if memory is not None:
            payload[memory_key] = memory

        try:
            response = requests.post(
                f"{API_URL}{endpoint}",
                json=payload,
                timeout=(5, 200),
            )
            response.raise_for_status()
        except requests.Timeout:
            raise gr.Error("الرد أخذ وقت طويل. جرّب مرة ثانية.")
        except requests.ConnectionError:
            raise gr.Error("تعذّر الاتصال بالـAPI. تأكّد إنّ Uvicorn شغّال.")
        except requests.HTTPError:
            raise gr.Error(f"الـAPI رجّع خطأ {response.status_code}: {response.text}")

        data = response.json()
        conversation = [
            *conversation,
            {"role": "user", "content": message},
            {"role": "assistant", "content": data["reply"]},
        ]
        return "", conversation, data[memory_key]

    with gr.Tab(title):
        memory = gr.State(None)
        chat = gr.Chatbot(value=start_chat(), label=title, rtl=True)
        message = gr.Textbox(
            label="رسالتك",
            placeholder="اكتب هون واضغط Enter",
            rtl=True,
        )
        reset = gr.Button("محادثة جديدة")

        message.submit(send, [message, chat, memory], [message, chat, memory])
        reset.click(lambda: ("", start_chat(), None), outputs=[message, chat, memory])


with gr.Blocks(title="منصة المحادثة") as demo:
    gr.Markdown("# منصة المحادثة")

    add_chat_tab(
        "مدرّب الضرب", "/education/chat", "state",
        "أي جدول بدك تتدرّب عليه؟ اختار ٥ أو ٦.",
    )
    add_chat_tab(
        "مساعد الميزانية", "/finance/chat", "state",
        "كم دخلك الشهري بالدينار؟",
    )
    add_chat_tab(
        "الشات العادي", "/chat", "history",
        "أهلًا! شو حاب تسأل؟",
    )


if __name__ == "__main__":
    demo.launch()