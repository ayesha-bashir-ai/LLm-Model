import shutil
from pathlib import Path

print("🧹 Cleaning up...")

# Remove logs
logs = Path("logs")
if logs.exists():
    for file in logs.glob("*.log"):
        file.unlink()

# Remove temp data
temp = Path("data/temporary")
if temp.exists():
    for item in temp.iterdir():
        if item.is_file():
            item.unlink()
        else:
            shutil.rmtree(item)

# Remove all __pycache__ folders
for cache in Path(".").rglob("__pycache__"):
    shutil.rmtree(cache)

print("✅ Cleanup complete!")