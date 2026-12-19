import torch
import pandas as pd
import re
from transformers import MT5Tokenizer, MT5ForConditionalGeneration

print("Loading model...")

# Load trained model
model_path = "model/kanuri_mt5"
tokenizer = MT5Tokenizer.from_pretrained(model_path)
model = MT5ForConditionalGeneration.from_pretrained(model_path)

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model.to(device)

print("Loading dictionary...")

# Load dataset as dictionary
dictionary = pd.read_csv("dataset/kanuri_cleaned.csv")
dictionary.columns = dictionary.columns.str.strip().str.lower()

# Normalize dataset
dictionary["english"] = dictionary["english"].astype(str)
dictionary["kanuri"] = dictionary["kanuri"].astype(str)

# Create dictionary
word_dict = dict(zip(dictionary["english"], dictionary["kanuri"]))

print("Model loaded successfully!")


# ðŸ”¥ TEXT CLEANING FUNCTION
def clean_text(text):
    text = text.lower().strip()
    text = re.sub(r"[^\w\s]", "", text)  # remove punctuation
    return text


# ðŸ”¥ DICTIONARY TRANSLATION (STRONG)
def dictionary_translate(text):
    text_clean = clean_text(text)

    # clean dictionary keys
    cleaned_dict = {clean_text(k): v for k, v in word_dict.items()}

    # exact match
    if text_clean in cleaned_dict:
        return cleaned_dict[text_clean]

    # word-by-word fallback
    words = text_clean.split()
    translated_words = []

    for w in words:
        if w in cleaned_dict:
            translated_words.append(cleaned_dict[w])
        else:
            translated_words.append(w)

    return " ".join(translated_words)


# ðŸ”¥ NEURAL TRANSLATION
def neural_translate(text):
    input_text = "translate English to Kanuri: " + text
    input_ids = tokenizer.encode(input_text, return_tensors="pt").to(device)

    output_ids = model.generate(
        input_ids,
        max_length=128,
        num_beams=5,
        early_stopping=True
    )

    return tokenizer.decode(output_ids[0], skip_special_tokens=True)


# ðŸ”¥ FINAL HYBRID SYSTEM (BEST VERSION)
def hybrid_translate(text):
    dict_output = dictionary_translate(text)

    # if dictionary found correct translation â†’ use it
    if dict_output != clean_text(text):
        return dict_output

    # otherwise use model
    return neural_translate(text)


# ðŸ”¥ INTERACTIVE LOOP
while True:
    text = input("\nEnter English sentence (or type quit): ")

    if text.lower() == "quit":
        break

    translation = hybrid_translate(text)
    print("Kanuri:", translation)