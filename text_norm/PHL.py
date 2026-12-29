import re
import unicodedata
from typing import List

from text_norm._common import remove_paralinguistic_tags

def normalize(text: str) -> str:
    """
    Filipino normalization (final stable version)
    
    Flow:
    1. Protect URL/email
    2. Remove accents
    3. Remove repeated characters
    4. Standardize spelling
    5. Clean up
    6. Remove punctuation (key: before restoring)
    7. Unify the spacing and the i/u glide
    8. Restore URL/email
    9. Uppercase
    
    Features:
    - Does not break URL / email
    - Suitable for ASR WER/CER
    """

    if not text or not text.strip():
        return text

    # Remove paralinguistic tags and filler words
    text = remove_paralinguistic_tags(text)

    protected_spans = []
    text = protect_special_content(text, protected_spans)

    # ===== Core normalization =====
    text = remove_accents(text)
    text = reduce_repeated_characters(text)
    text = standardize_spelling(text)

    # ===== Post-processing =====
    text = clean_text(text)

    text = remove_punctuation(text)   # 👈 key: before restore

    text = unify_spacing(text)
    text = unify_glides(text)

    text = restore_protected_content(text, protected_spans)

    text = text.upper()

    return text


# =========================
# Protect / restore
# =========================

def protect_special_content(text: str, protected_spans: List) -> str:
    """Protect URL and email"""
    patterns = [
        r'https?://\S+',
        r'\b[\w.-]+@[\w.-]+\.\w+\b'
    ]

    for pattern in patterns:
        for match in re.finditer(pattern, text):
            idx = len(protected_spans)
            protected_spans.append(match.group())

            text = (
                text[:match.start()]
                + f" PROTECTED_{idx} "
                + text[match.end():]
            )
    return text


def restore_protected_content(text: str, protected_spans: List) -> str:
    """Restore URL / email"""
    for i, content in enumerate(protected_spans):
        text = text.replace(f"PROTECTED_{i}", content)
    return text


# =========================
# Normalization steps
# =========================

def remove_accents(text: str) -> str:
    return unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode('utf-8')


def reduce_repeated_characters(text: str) -> str:
    # "oo" (yes) must not become "o" (or)
    return re.sub(r'(?!\boo\b)([a-z])\1+', r'\1', text, flags=re.IGNORECASE)


def standardize_spelling(text: str) -> str:
    # Repeated letters are already reduced here, so "doon" arrives as "don".
    SPELLING_VARIANTS = {
        'azucar': 'asukal',
        'kompyuter': 'komputer',
        'nang': 'ng',
        # One word, written with either o or u
        'dun': 'don',
        'nun': 'non',
        'nung': 'nong',
        'ganun': 'ganon',
        'ganung': 'ganong',
        'yun': 'yon',
        'yung': 'yong',
        'iyun': 'iyon',
        'iyung': 'iyong',
        # Other common double spellings
        'kase': 'kasi',
        'ok': 'okay',
        'um': 'uhm',
    }

    words = text.split()
    out = []

    for word in words:
        word_lower = remove_accents(word.lower())
        stem = re.sub(r'[^\w]', '', word_lower)

        if stem in SPELLING_VARIANTS:
            new = adjust_case(word, SPELLING_VARIANTS[stem])
            punctuation = re.sub(r'[\w]', '', word)
            out.append(new + punctuation)
        else:
            out.append(word)

    return ' '.join(out)


def adjust_case(original: str, replacement: str) -> str:
    if original.isupper():
        return replacement.upper()
    elif original.istitle():
        return replacement.capitalize()
    return replacement.lower()


def unify_spacing(text: str) -> str:
    """
    Common words written with or without a space:
    nalang = na lang, pag aaral = pag-aaral
    """
    SPLIT = {
        'diba': 'di ba',
        'kaba': 'ka ba',
        'kana': 'ka na',
        'nalang': 'na lang',
        'nanaman': 'na naman',
        'napo': 'na po',
        'narin': 'na rin',
        'palang': 'pa lang',
        'parin': 'pa rin',
        'sainyo': 'sa inyo',
        'sakanila': 'sa kanila',
        'sakaniya': 'sa kaniya',
        'sakanya': 'sa kanya',
        'sayo': 'sa yo',
    }
    text = ' '.join(SPLIT.get(word.lower(), word) for word in text.split())
    # One g is enough: a solid "paggawa" is already "pagawa" here
    return re.sub(r'\b([mnp]a)(?:g\s+g?|gg)(?=[a-z])', r'\1g', text, flags=re.IGNORECASE)


def unify_glides(text: str) -> str:
    """siya = sya, niyo = nyo, diyan = dyan, puwede = pwede, kuwento = kwento"""
    return re.sub(
        r'(?<=[b-df-hj-np-tv-z])(?:i(?=y[aeiou])|u(?=w[aeiou]))',
        '', text, flags=re.IGNORECASE
    )


# =========================
# Post-processing
# =========================

def clean_text(text: str) -> str:
    text = re.sub(r'([.,!?])\1+', r'\1', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def remove_punctuation(text: str) -> str:
    """
    Remove all punctuation (ASR-friendly version)
    Keep: letters + digits + spaces
    """
    return re.sub(r'[^a-zA-Z0-9\s]', '', text)


# =========================
# API
# =========================

def get_normalizer(language_code: str):
    if language_code.upper() in ('FIL', 'PHL'):
        return normalize
    raise ValueError(f"Unsupported language: {language_code}")