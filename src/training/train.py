import torch
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    TrainingArguments,
    Trainer
)
from datasets import Dataset
from peft import LoraConfig, get_peft_model, TaskType
from loguru import logger

from src.training.data_preparation import BookDataProcessor


# =====================
# CONFIG
# =====================
MODEL_NAME = "Qwen/Qwen2.5-3B-Instruct"
OUTPUT_DIR = "models/fine_tuned/courage_bot"

BOOK_PATH = "data/raw/courage_is_calling.txt"


# =====================
# LOAD & PREPARE DATA
# =====================
logger.info("📚 Loading book data...")

processor = BookDataProcessor(
    book_path=BOOK_PATH,
    config={}
)

text = processor.extract_text()
chunks = processor.create_chunks(text)
examples = processor.create_training_examples(chunks)

logger.info(f"✅ Dataset size: {len(examples)}")

# =====================
# FORMAT DATA FOR LLM
# =====================
def format_example(ex):
    return {
        "text": f"""### Instruction:
{ex['instruction']}

### Input:
{ex['input']}

### Response:
{ex['output']}"""
    }

formatted_data = [format_example(ex) for ex in examples]

dataset = Dataset.from_list(formatted_data)


# =====================
# TOKENIZER
# =====================
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, trust_remote_code=True)

# =====================
# TOKENIZATION FUNCTION
# =====================
def tokenize(example):
    return tokenizer(
        example["text"],
        truncation=True,
        padding="max_length",
        max_length=512
    )

dataset = dataset.map(tokenize)


# =====================
# LOAD MODEL
# =====================
logger.info("🧠 Loading base model...")

model = AutoModelForCausalLM.from_pretrained(
    MODEL_NAME,
    torch_dtype=torch.float16,
    device_map="auto",
    trust_remote_code=True
)


# =====================
# LoRA CONFIG (IMPORTANT CHANGE)
# =====================
lora_config = LoraConfig(
    task_type=TaskType.CAUSAL_LM,
    r=8,
    lora_alpha=32,
    lora_dropout=0.1,
    bias="none",
    target_modules=[
        "q_proj",
        "k_proj",
        "v_proj",
        "o_proj"
    ]
)

model = get_peft_model(model, lora_config)

logger.info("✅ LoRA applied successfully")


# =====================
# TRAINING SETTINGS (UPDATED)
# =====================
training_args = TrainingArguments(
    output_dir=OUTPUT_DIR,
    per_device_train_batch_size=2,
    gradient_accumulation_steps=8,
    learning_rate=2e-4,
    num_train_epochs=4,
    logging_steps=10,
    save_steps=100,
    save_total_limit=2,
    fp16=True,
    warmup_steps=100,
    weight_decay=0.01,
    report_to="none"
)


# =====================
# TRAINER
# =====================
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=dataset
)


# =====================
# TRAIN
# =====================
logger.info("🚀 Training started...")
trainer.train()


# =====================
# SAVE MODEL
# =====================
model.save_pretrained(OUTPUT_DIR)
tokenizer.save_pretrained(OUTPUT_DIR)

logger.info("🎉 Training complete! Model saved.")