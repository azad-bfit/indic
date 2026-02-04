import os
import sys

# Change to fairseq directory so Hydra can find config files
fairseq_dir = os.path.join(os.path.dirname(__file__), "fairseq")
os.chdir(fairseq_dir)
sys.path.insert(0, fairseq_dir)

from transliterate_text import transliterate_text

lang = "hi"  # language code (e.g., 'hi' for Hindi)
src_script_type = "en"  # default source script type
sample = "namaste mera naam azad hai."
print(transliterate_text(sample, lang=lang, src_script_type=src_script_type))
