"""
Fine-tune Qwen2-0.5B on Courage Is Calling (CPU-safe + stable Trainer)
"""

import torch
import yaml
from loguru import logger

from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling
)

from datasets import Dataset
from peft import LoraConfig, get_peft_model, TaskType

from src.training.data_preparation import BookDataProcessor


class CourageChatbotTrainer:
    def __init__(self, config_path="config/config.yaml"):
        with open(config_path, "r", encoding="utf-8") as f:
            self.config = yaml.safe_load(f)

        self.model_name = self.config["model"]["name"]
        self.output_dir = self.config["training"]["output_dir"]

        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        logger.info("🚀 Training initialized")
        logger.info(f"📱 Device: {self.device}")

    # =====================
    # DATA PREPARATION
    # =====================
    def prepare_data(self):
        processor = BookDataProcessor(
            self.config["data"]["book_path"],
            self.config
        )

        text = processor.extract_text()

        chunks = processor.create_chunks(text)[:120]  # safe CPU limit
        examples = processor.create_training_examples(chunks)

        dataset = Dataset.from_list([
            {
                "text": f"""### Instruction:
{ex['instruction']}

### Input:
{ex['input']}

### Response:
{ex['output']}"""
            }
            for ex in examples
        ])

        tokenizer = AutoTokenizer.from_pretrained(
            self.model_name,
            trust_remote_code=True
        )

        tokenizer.pad_token = tokenizer.eos_token
        tokenizer.padding_side = "right"

        def tokenize(batch):
            return tokenizer(
                batch["text"],
                truncation=True,
                padding="max_length",
                max_length=256
            )

        dataset = dataset.map(
            tokenize,
            batched=True,
            remove_columns=["text"]
        )

        return dataset, tokenizer

    # =====================
    # TRAINING
    # =====================
    def train(self):
        logger.info("📚 Loading base model...")

        tokenizer = AutoTokenizer.from_pretrained(
            self.model_name,
            trust_remote_code=True
        )
        tokenizer.pad_token = tokenizer.eos_token

        model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            torch_dtype=torch.float32,   # CPU safe
            device_map=None,
            trust_remote_code=True
        )

        model.config.use_cache = False

        # =====================
        # DATA
        # =====================
        dataset, tokenizer = self.prepare_data()

        # =====================
        # LoRA
        # =====================
        logger.info("🔧 Applying LoRA...")

        lora_config = LoraConfig(
            task_type=TaskType.CAUSAL_LM,
            r=self.config["model"]["lora_r"],
            lora_alpha=self.config["model"]["lora_alpha"],
            lora_dropout=self.config["model"]["lora_dropout"],
            bias="none",
            target_modules=["q_proj", "k_proj", "v_proj", "o_proj"]
        )

        model = get_peft_model(model, lora_config)
        model.print_trainable_parameters()

        # =====================
        # DATA COLLATOR (IMPORTANT FIX)
        # =====================
        data_collator = DataCollatorForLanguageModeling(
            tokenizer=tokenizer,
            mlm=False
        )

        # =====================
        # TRAINING ARGS
        # =====================
        lr = float(self.config["training"]["learning_rate"])

        args = TrainingArguments(
            output_dir=self.output_dir,
            per_device_train_batch_size=self.config["training"]["batch_size"],
            gradient_accumulation_steps=self.config["training"]["gradient_accumulation"],
            num_train_epochs=self.config["training"]["epochs"],
            learning_rate=lr,

            fp16=False,  # CPU safe

            logging_steps=10,
            save_steps=100,
            save_total_limit=1,

            remove_unused_columns=False,
            dataloader_num_workers=0,
            report_to="none"
        )

        # =====================
        # TRAINER (FIXED)
        # =====================
        trainer = Trainer(
            model=model,
            args=args,
            train_dataset=dataset,
            data_collator=data_collator
        )

        logger.info("🚀 Training started...")
        trainer.train()

        # =====================
        # SAVE
        # =====================
        model.save_pretrained(self.output_dir)
        tokenizer.save_pretrained(self.output_dir)

        logger.info(f"✅ Model saved at {self.output_dir}")


if __name__ == "__main__":
    trainer = CourageChatbotTrainer()
    trainer.train()