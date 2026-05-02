"""
Main Chat Application with Session Sidebar
Fixed for YOUR Gradio version (tuple format)
"""

import gradio as gr
import requests
from src.chat.session_manager import SessionManager


class CourageChatbotUI:
    def __init__(self):
        self.session_manager = SessionManager()
        self.api_url = "http://localhost:8000"

    def get_all_sessions_for_sidebar(self):
        sessions = self.session_manager.get_all_sessions()

        return [
            [
                s["name"],
                s["id"],
                len(s.get("messages", [])),
                s.get("preview", "New chat")[:50]
            ]
            for s in sessions
        ]

    # ---------------- CHAT ----------------
    def chat_response(self, message, history, session_state):

        if not message.strip():
            return history, session_state

        session_id = session_state.get("current_session")

        if not session_id:
            session_id = self.session_manager.create_session()
            session_state["current_session"] = session_id

        try:
            response = requests.post(
                f"{self.api_url}/chat",
                json={"message": message, "session_id": session_id}
            )

            bot_response = (
                response.json()["response"]
                if response.status_code == 200
                else "I can only answer about 'Courage Is Calling'."
            )

        except Exception:
            bot_response = f"Based on Courage Is Calling: {message}"

        # save backend memory
        self.session_manager.add_message(session_id, "user", message)
        self.session_manager.add_message(session_id, "assistant", bot_response)

        # ✅ TUPLE FORMAT ONLY (Gradio Chatbot default)
        history = history or []
        history.append((message, bot_response))

        return history, session_state

    # ---------------- NEW CHAT ----------------
    def new_chat(self, session_state):
        session_id = self.session_manager.create_session()
        session_state["current_session"] = session_id
        return [], session_state

    # ---------------- LOAD SESSION ----------------
    def load_session(self, evt: gr.SelectData, session_state):

        row_index = evt.index[0]

        sessions = self.session_manager.get_all_sessions()

        session_id = sessions[row_index]["id"]

        session_state["current_session"] = session_id

        messages = self.session_manager.get_messages(session_id)

        history = []
        for msg in messages:
            if msg["role"] == "user":
                history.append((msg["content"], ""))
            else:
                if history and history[-1][1] == "":
                    history[-1] = (history[-1][0], msg["content"])
                else:
                    history.append(("", msg["content"]))

        return history, session_state

    # ---------------- REFRESH ----------------
    def refresh_sidebar(self):
        return self.get_all_sessions_for_sidebar()


# =========================
# INIT
# =========================
ui = CourageChatbotUI()

with gr.Blocks(theme=gr.themes.Soft(), title="⚔️ Courage Chatbot") as demo:

    gr.Markdown("# ⚔️ Courage Is Calling Chatbot")

    with gr.Row():

        # ---------------- SIDEBAR ----------------
        with gr.Column(scale=1, min_width=280):

            gr.Markdown("### 💬 Chat History")

            new_chat_btn = gr.Button("➕ New Chat", variant="primary")

            sessions_df = gr.Dataframe(
                value=ui.get_all_sessions_for_sidebar(),
                interactive=True
            )

            refresh_btn = gr.Button("🔄 Refresh Sessions")

        # ---------------- MAIN CHAT ----------------
        with gr.Column(scale=3):

            chatbot = gr.Chatbot(height=500)

            msg = gr.Textbox(
                placeholder="Ask about courage...",
                lines=2
            )

            send_btn = gr.Button("Send", variant="primary")

            status = gr.Markdown("Ready ✔")

    session_state = gr.State({"current_session": None})

    # ---------------- EVENTS ----------------

    send_btn.click(
        ui.chat_response,
        [msg, chatbot, session_state],
        [chatbot, session_state]
    )

    msg.submit(
        ui.chat_response,
        [msg, chatbot, session_state],
        [chatbot, session_state]
    )

    new_chat_btn.click(
        ui.new_chat,
        [session_state],
        [chatbot, session_state]
    )

    sessions_df.select(
        ui.load_session,
        [session_state],
        [chatbot, session_state]
    )

    refresh_btn.click(
        ui.refresh_sidebar,
        outputs=sessions_df
    )


if __name__ == "__main__":
    demo.launch(
        theme=gr.themes.Soft(),
        share=True,
        server_name="0.0.0.0",
        server_port=7860
    )