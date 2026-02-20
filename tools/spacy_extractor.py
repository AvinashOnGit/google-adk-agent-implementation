import spacy
from spacy.matcher import Matcher
from typing import List, Dict

nlp = spacy.load("en_core_web_sm")
matcher = Matcher(nlp.vocab)

# Patterns for intents
patterns = {
    "GET_ACCOUNTS": [[{"LOWER": {"IN": ["account", "accounts", "list accounts"]}}]],
    "GET_BALANCE": [[{"LOWER": {"IN": ["balance", "how much", "remaining"]}}]],
    "TRANSFER": [[{"LOWER": {"IN": ["transfer", "send", "move", "pay"]}}]],
    "CARD_STATUS": [[{"LOWER": {"IN": ["card", "freeze", "block", "status"]}}]],
    "TRANSACTIONS": [[{"LOWER": {"IN": ["transaction", "history", "spent"]}}]],
}
for intent, pat in patterns.items():
    matcher.add(intent, pat)

def extract_subrequests(user_request: str) -> List[Dict]:
    doc = nlp(user_request)
    matches = matcher(doc)
    subrequests = []
    for match_id, start, end in matches:
        intent = nlp.vocab.strings[match_id].lower()
        entities = {}
        for ent in doc.ents:
            if ent.label_ == "MONEY":
                entities["amount"] = ent.text
            elif ent.label_ in ("CARDINAL", "PRODUCT"):
                if "account" in user_request.lower():
                    entities.setdefault("accounts", []).append(ent.text)
                elif "card" in user_request.lower():
                    entities["card_id"] = ent.text
        subrequests.append({
            "intent": intent,
            "associated_entities": entities
        })
    if not subrequests:  # fallback
        lower = user_request.lower()
        if "balance" in lower: subrequests.append({"intent": "get_balance", "associated_entities": {}})
        elif "transfer" in lower or "send" in lower: subrequests.append({"intent": "transfer", "associated_entities": {}})
    return subrequests or [{"intent": "unknown", "associated_entities": {}}]