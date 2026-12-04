import re
import unicodedata


def normalize_text(text):

    # Normalize Unicode characters
    text = unicodedata.normalize("NFKC", text)

    # Convert to lowercase
    text = text.lower()

    # Remove invisible formatting characters
    text = "".join(
        char for char in text
        if unicodedata.category(char) != "Cf"
    )

    # Normalize obfuscated credentials
    text = re.sub(
        r"\bo[\s._-]*t[\s._-]*p\b",
        "otp",
        text
    )

    text = re.sub(
        r"\bp[\s._-]*i[\s._-]*n\b",
        "pin",
        text
    )

    # Normalize whitespace
    text = re.sub(r"\s+", " ", text)

    return text.strip()