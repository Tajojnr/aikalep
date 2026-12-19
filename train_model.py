import pandas as pd
import torch
from transformers import MT5Tokenizer, MT5ForConditionalGeneration
from torch.utils.data import Dataset, DataLoader

# =========================
# LOAD DATASET
# =========================
data = pd.read_csv("dataset/kanuri_cleaned.csv")

data = data.dropna()
data.columns = data.columns.str.strip().str.lower()

# Normalize text (KEEP Ç intact)
data["english"] = data["english"].str.lower().str.strip()
data["kanuri"] = data["kanuri"].str.lower().str.strip()

print("Dataset size:", len(data))

# =========================
# LOAD mT5 MODEL
# =========================
tokenizer = MT5Tokenizer.from_pretrained("google/mt5-small")
model = MT5ForConditionalGeneration.from_pretrained("google/mt5-small")

# =========================
# DATASET CLASS
# =========================
class TranslationDataset(Dataset):
    def __init__(self, data, tokenizer, max_len=128):
        self.data = data
        self.tokenizer = tokenizer
        self.max_len = max_len

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        row = self.data.iloc[idx]

        input_text = "translate English to Kanuri: " + row["english"]
        target_text = row["kanuri"]

        input_enc = self.tokenizer(
            input_text,
            max_length=self.max_len,
            padding="max_length",
            truncation=True,
            return_tensors="pt"
        )

        target_enc = self.tokenizer(
            target_text,
            max_length=self.max_len,
            padding="max_length",
            truncation=True,
            return_tensors="pt"
        )

        labels = target_enc["input_ids"].squeeze()
        labels[labels == tokenizer.pad_token_id] = -100

        return {
            "input_ids": input_enc["input_ids"].squeeze(),
            "attention_mask": input_enc["attention_mask"].squeeze(),
            "labels": labels
        }

# =========================
# DATALOADER
# =========================
train_dataset = TranslationDataset(data, tokenizer)
train_loader = DataLoader(train_dataset, batch_size=4, shuffle=True)

# =========================
# DEVICE
# =========================
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model.to(device)

# =========================
# OPTIMIZER
# =========================
optimizer = torch.optim.AdamW(model.parameters(), lr=5e-5)

# =========================
# TRAINING LOOP
# =========================
epochs = 40

for epoch in range(epochs):
    model.train()
    total_loss = 0

    for batch in train_loader:
        optimizer.zero_grad()

        input_ids = batch["input_ids"].to(device)
        attention_mask = batch["attention_mask"].to(device)
        labels = batch["labels"].to(device)

        outputs = model(
            input_ids=input_ids,
            attention_mask=attention_mask,
            labels=labels
        )

        loss = outputs.loss
        loss.backward()
        optimizer.step()

        total_loss += loss.item()

    print(f"Epoch {epoch+1}, Loss: {total_loss/len(train_loader):.4f}")

# =========================
# SAVE MODEL
# =========================
model.save_pretrained("model/kanuri_mt5")
tokenizer.save_pretrained("model/kanuri_mt5")

print("âœ… mT5 Training complete!")