import sys
import subprocess

print("🧪 Running tests for Courage Is Calling Chatbot...")

# Check venv
if sys.prefix == sys.base_prefix:
    print("⚠️ Please activate virtual environment first!")
    sys.exit(1)

# Run pytest
subprocess.run([
    "pytest",
    "tests/",
    "-v",
    "--cov=src"
])

print("✅ Tests completed!")