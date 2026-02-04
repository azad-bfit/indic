from ai4bharat.transliteration import XlitEngine
from fairseq import checkpoint_utils, distributed_utils, options, tasks, utils
import sys
import unicodedata
import re

# Configuration
lang = "hi"  # language code (e.g., 'hi' for Hindi)
src_script_type = "en"  # user-specified source script type
word = "namaste mera naam azad hai."  # word to transliterate

# Heuristic: if the input word contains Latin letters, prefer 'en' as source script
def _is_latin_text(s: str) -> bool:
    for ch in s:
        if ch.isalpha():
            try:
                if "LATIN" not in unicodedata.name(ch):
                    return False
            except ValueError:
                return False
    return True

if _is_latin_text(word):
    if src_script_type != "en":
        print("Input looks like Latin script; overriding src_script_type to 'en'")
        src_script_type = "en"

# Initialize the transliteration engine with a helpful error message
try:
    e = XlitEngine(lang, beam_width=4, src_script_type=src_script_type)
except NotImplementedError:
    print(
        "NotImplementedError: requested src_script_type not supported by XlitEngine."
        " Try using src_script_type='en' for Latin input or pick a supported script."
    )
    sys.exit(1)

# Tokenize input while preserving spaces and punctuation
def tokenize_preserve(s: str):
    # matches words (alphanumeric + underscore), punctuation, and whitespace
    return re.findall(r"\w+|[^\w\s]+|\s+", s, flags=re.UNICODE)

tokens = tokenize_preserve(word)
result_parts = []
for tok in tokens:
    # transliterate only word-like tokens; keep punctuation/whitespace as-is
    if tok.strip() and re.match(r"^\w+$", tok, flags=re.UNICODE):
        try:
            out = e.translit_word(tok, topk=1)
            # handle different output shapes defensively
            if isinstance(out, dict):
                candidate = out.get(lang, [tok])[0]
            elif isinstance(out, (list, tuple)):
                candidate = out[0]
            else:
                candidate = str(out)
        except Exception:
            candidate = tok
        result_parts.append(candidate)
    else:
        result_parts.append(tok)

transliterated_text = "".join(result_parts)
print(transliterated_text)
