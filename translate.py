import os
import re

import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(BASE_DIR, "model", "kanuri_mt5")
DATASET_PATH = os.path.join(BASE_DIR, "dataset", "kanuri_cleaned.csv")

# ==========================================================
# LAZY-LOADED RESOURCES
# ==========================================================

_cleaned_dict = None
_torch = None
_tokenizer = None
_model = None
_device = None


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
# LOAD DICTIONARY (first use only)
# ==========================================================

def get_dictionary():

    global _cleaned_dict

    if _cleaned_dict is not None:
        return _cleaned_dict

    print("Loading Translation Dataset...")

    dictionary = pd.read_csv(
        DATASET_PATH,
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

    _cleaned_dict = {
        clean_text(k): v
        for k, v in word_dict.items()
    }

    print("Translation Dataset Ready.")

    return _cleaned_dict


# ==========================================================
# LOAD NEURAL MODEL (first use only)
# ==========================================================

def get_model():

    global _torch, _tokenizer, _model, _device

    if _model is not None:
        return _tokenizer, _model, _device

    if not os.path.isdir(MODEL_PATH):
        raise FileNotFoundError(f"Local translation model not found: {MODEL_PATH}")

    print("Loading AI Translation Model...")

    import torch
    from transformers import MT5Tokenizer, MT5ForConditionalGeneration

    _torch = torch

    _tokenizer = MT5Tokenizer.from_pretrained(MODEL_PATH)
    _model = MT5ForConditionalGeneration.from_pretrained(MODEL_PATH)

    _device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    _model.to(_device)

    print("Translator Ready.")

    return _tokenizer, _model, _device


# ==========================================================
# DICTIONARY TRANSLATION
# ==========================================================

def dictionary_translate(text):

    text_clean = clean_text(text)

    cleaned_dict = get_dictionary()

    # Exact match

    if text_clean in cleaned_dict:

        return cleaned_dict[text_clean]

    # Word-by-word fallback

    words = text_clean.split()

    translated = []

    for word in words:

        if word in cleaned_dict:

            translated.append(cleaned_dict[word])

        else:

            translated.append(word)

    return " ".join(translated)


# ==========================================================
# MT5 TRANSLATION
# ==========================================================

def neural_translate(text):

    tokenizer, model, device = get_model()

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

    try:

        return neural_translate(text)

    except (ImportError, FileNotFoundError):

        # Local neural-model dependencies and weights are optional.

        print("Neural model unavailable; using dictionary translation.")

        return dictionary_result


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