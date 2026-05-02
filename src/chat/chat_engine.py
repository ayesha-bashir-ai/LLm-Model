import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel
from loguru import logger

from src.chat.session_manager import SessionManager
from src.responsible_ai.guardrails import ResponsibleAIGuard


class ChatEngine:
    def __init__(self, model_path: str, base_model: str):

        self.session_manager = SessionManager()
        self.guard = ResponsibleAIGuard()

        # 🔥 Store paths (DO NOT load model here)
        self.base_model = base_model
        self.model_path = model_path

        self.tokenizer = None
        self.model = None
        self._loaded = False

        logger.info("🧠 ChatEngine initialized (lazy loading enabled)")

    # ---------------------------
    # LAZY MODEL LOADING (FIX)
    # ---------------------------
    def load_model(self):

        if self._loaded:
            return

        logger.info("🧠 Loading model (first request)...")

        self.tokenizer = AutoTokenizer.from_pretrained(
            self.base_model,
            trust_remote_code=True
        )
        self.tokenizer.pad_token = self.tokenizer.eos_token

        base_model_obj = AutoModelForCausalLM.from_pretrained(
            self.base_model,
            torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
            device_map="auto",
            trust_remote_code=True,
            low_cpu_mem_usage=True
        )

        self.model = PeftModel.from_pretrained(
            base_model_obj,
            self.model_path
        )

        self.model.eval()
        self._loaded = True

        logger.info("✅ Model loaded successfully")

    # ---------------------------
    # BUILD PROMPT
    # ---------------------------
    def build_prompt(self, messages):

        prompt = (
            "You are an AI trained ONLY on 'Courage Is Calling' by Ryan Holiday.\n"
            "If answer is not in the book, say: I don't know from the book.\n\n"
        )

        for msg in messages:
            role = msg["role"]
            content = msg["content"]

            if role == "user":
                prompt += f"User: {content}\n"
            else:
                prompt += f"Assistant: {content}\n"

        prompt += "Assistant: "
        return prompt

    # ---------------------------
    # GENERATE RESPONSE
    # ---------------------------
    def _generate(self, prompt):

        # 🔥 IMPORTANT: ensure model is loaded
        self.load_model()

        inputs = self.tokenizer(
            prompt,
            return_tensors="pt",
            truncation=True,
            max_length=1024
        ).to(self.model.device)

        with torch.no_grad():
            output = self.model.generate(
                **inputs,
                max_new_tokens=200,
                temperature=0.7,
                top_p=0.9,
                do_sample=True
            )

        response = self.tokenizer.decode(output[0], skip_special_tokens=True)

        return response.split("Assistant:")[-1].strip()

    # ---------------------------
    # MAIN PIPELINE
    # ---------------------------
    def generate_response(self, session_id: str, user_input: str):

        # 1. Save user message
        self.session_manager.add_message(session_id, "user", user_input)

        # 2. Get history
        messages = self.session_manager.get_messages(session_id)

        # 3. Build prompt
        prompt = self.build_prompt(messages)

        # 4. Generate model output
        raw_response = self._generate(prompt)

        # 5. Guardrails check
        result = self.guard.process(
            user_input=user_input,
            response=raw_response,
            session_id=session_id
        )

        final_response = result["final"]

        # 6. Save assistant response
        self.session_manager.add_message(session_id, "assistant", final_response)

        return {
            "response": final_response,
            "checks": result["checks"]
        }