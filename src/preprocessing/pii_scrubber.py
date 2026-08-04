import re

class PIIScrubber:
    def __init__(self):
        self.email_pattern = re.compile(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+')
        self.phone_pattern = re.compile(r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}')
        self.credit_card_pattern = re.compile(r'\b(?:\d[ -]*?){13,16}\b')

    def sanitize(self, text: str) -> str:
        if not text:
            return ""
        sanitized = self.email_pattern.sub("[REDACTED_EMAIL]", text)
        sanitized = self.phone_pattern.sub("[REDACTED_PHONE]", sanitized)
        sanitized = self.credit_card_pattern.sub("[REDACTED_CARD]", sanitized)
        return sanitized
