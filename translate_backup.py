import torch
import pandas as pd
import re
from transformers import MT5Tokenizer, MT5ForConditionalGeneration

# ==========================================================
# LOAD MODEL
# ==========================================================

print("Loading AI Translation Model...")

model_path = "model/kanuri_mt5"

tokenizer = MT5Tokenizer.from_pretrained(model_path)
model = MT5ForConditionalGeneration.from_pretrained(model_path)

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model.to(device)

# ==========================================================
# LOAD DATASET
# ==========================================================

print("Loading Translation Dataset...")

dictionary = pd.read_csv(
    "dataset/kanuri_cleaned.csv",
    encoding="utf-8-sig"
)

dictionary.columns = dictionary.columns.str.strip().str.lower()

dictionary["english"] = dictionary["english"].astype(str)
dictionary["kanuri"] = dictionary["kanuri"].astype(str)

word_dict = dict(
    zip(
        dictionary["english"],
        dictionary["kanuri"]
    )
)

print("Translator Ready.")

# ==========================================================
# CLEAN TEXT
# ==========================================================

def clean_text(text):

    text = str(text).lower().strip()

    text = re.sub(
        r"[^\w\s]",
        "",
        text
    )

    return text


# ==========================================================
# DICTIONARY TRANSLATION
# ==========================================================

def dictionary_translate(text):

    text_clean = clean_text(text)

    cleaned_dict = {

        clean_text(k): v

        for k, v in word_dict.items()

    }

    # Exact match

    if text_clean in cleaned_dict:

        return cleaned_dict[text_clean]

    # Word-by-word fallback

    words = text_clean.split()

    translated = []

    for word in words:

        if word in cleaned_dict:

            translated.append(

                cleaned_dict[word]

            )

        else:

            translated.append(word)

    return " ".join(translated)


# ==========================================================
# MT5 TRANSLATION
# ==========================================================

def neural_translate(text):

    input_text = (
        "translate English to Kanuri: "
        + text
    )

    input_ids = tokenizer.encode(

        input_text,

        return_tensors="pt"

    ).to(device)

    output_ids = model.generate(

        input_ids,

        max_length=128,

        num_beams=5,

        early_stopping=True

    )

    return tokenizer.decode(

        output_ids[0],

        skip_special_tokens=True

    )


# ==========================================================
# HYBRID TRANSLATION
# ==========================================================

def hybrid_translate(text):

    dictionary_result = dictionary_translate(text)

    if dictionary_result != clean_text(text):

        return dictionary_result

    return neural_translate(text)


# ==========================================================
# FLASK FUNCTION
# ==========================================================

def translate_text(text):

    if text is None:

        return ""

    text = text.strip()

    if text == "":

        return ""

    return hybrid_translate(text)