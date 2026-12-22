"""Small jobs for the small model: question type and translation."""

import re

from llm.models import quick

LANGUAGES = {"en": "English", "tr": "Turkish"}


def classify(question, last_kind=None):
    """Returns ("political" | "medical", language, the prompt that was sent, the raw reply)."""
    prompt = ("Classify a question for a chat app. Reply with two words: the type and the language.\n"
              "Type: medical if it is about health, medicine, symptoms, treatment or nutrition. "
              "Otherwise political, which also covers news, the economy and society.\n"
              "Language: en or tr. Use en for any other language.\n")
    if last_kind:
        prompt += f"The question before it was {last_kind}. If this one only makes sense as a follow-up, keep that type.\n"
    prompt += f"Example reply: medical en\n\nQuestion: {question}"
    reply = quick(prompt).lower()
    kind = "medical" if "medical" in reply else "political"
    language = "tr" if re.search(r"\btr\b|turkish", reply) else "en"
    return kind, language, prompt, reply


def translate(text, language):
    return quick(f"Translate this question to {LANGUAGES[language]}. Keep the meaning and the tone. "
                 f"Reply with the translation only.\n\n{text}")
