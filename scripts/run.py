import sys

# =========================
# VENV CHECK (ADD THIS FIRST)
# =========================
if sys.prefix == sys.base_prefix:
    print("⚠️ Please activate virtual environment first!")
    sys.exit(1)

import os
import subprocess
from pathlib import Path

print("⚔️ Starting Courage Is Calling Chatbot...")

model_path = Path("models/fine_tuned/courage_bot")

if not model_path.exists():
    print("📚 Model not found. Running fine-tuning first...")
    subprocess.run(["python", "src/training/fine_tune.py"], check=True)

print("🌐 Starting web interface at http://localhost:7860")
subprocess.run(["python", "src/chat/app.py"])