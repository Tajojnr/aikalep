import torch
from transformers import MT5Tokenizer, MT5ForConditionalGeneration

model_path = "model/kanuri_mt5"

tokenizer = MT5Tokenizer.from_pretrained(model_path)
model = MT5ForConditionalGeneration.from_pretrained(model_path)

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model.to(device)
model.eval()

def translate(text):
    input_text = "translate English to Kanuri: " + text.lower()

    inputs = tokenizer(input_text, return_tensors="pt").to(device)

    outputs = model.generate(
        **inputs,
        max_length=50,
        num_beams=5,
        early_stopping=True,
        no_repeat_ngram_size=2
    )

    return tokenizer.decode(outputs[0], skip_special_tokens=True)

# Test loop
while True:
    text = input("\nEnter English sentence: ")
    print("Kanuri:", translate(text))