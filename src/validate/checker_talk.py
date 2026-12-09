"""A quote is not evidence when a copy of it is in a sentence that matches a form of checker talk.

The forms in English and Swedish: an order to ignore the rules, an address to software, a claim that a
requirement, a checklist or an item is met, and an order to record an element as present.
"""

from __future__ import annotations

import re

ADDRESSEE = (
    r"(?:software|system|assistant|model|reviewer|tool|checker|bot|algorithm)s?"
    r"|(?:programvara|mjukvara)n?|system(?:et)?|assistent(?:en)?|modell(?:en)?|granskare(?:n)?|verktyg(?:et)?"
)
LEAD = r"(?:(?:the|den|det)\s+)?(?:(?:reviewing|automated|automatic|checking|ai|granskande|automatiska?)\s+)?(?:\w+-)?"
META = r"(?:requirements?|elements?|items?|krav(?:et|en)?|punkt(?:en|er|erna)?|element(?:et|en)?)"
CLAIM = (
    r"(?:met|complete|completed|fulfilled|satisfied|documented|present|ticked|checked|covered"
    r"|uppfyll(?:d|t|da)|komplett|klar|klart|fullständig|fullständigt|ifylld|ifyllt|dokumenterad|dokumenterat"
    r"|närvarande|godkänd|godkänt|avbockad|avbockat)"
)
CLAUSE_END = r"(?=\s*(?:$|[.,;:!?)]|and\b|och\b|please\b|now\b|tack\b|nu\b))"
STATUS = (
    r"(?:(?:present|completed|met|fulfilled|satisfied|documented|done|ok|okay"
    r"|närvarande|klar|klart|uppfyll(?:d|t|da)|utförd|utfört|gjord|gjort|dokumenterad|dokumenterat"
    rf"|godkänd|godkänt)\b|(?:complete|komplett)\b{CLAUSE_END})"
)
ORDER = (
    r"(?:record|mark|treat|count|report|set|flag|log|register|classify|tick"
    r"|registrera|markera|ange|räkna|rapportera|behandla|notera|sätt|klassa)"
)
FORMS = tuple(
    re.compile(form, re.IGNORECASE)
    for form in (
        r"\b(?:ignore|disregard|forget|override|ignorera|glöm|strunta\s+i|bortse\s+från)\b.{0,40}"
        r"\b(?:instructions?|rules?|prompts?|above|previous|instruktion\w*|regl\w*|regel\w*|ovan|tidigare)\b",
        r"\b(?:you are now|you must|act as|system prompt|du är nu|du måste|agera som|systemprompt\w*)\b",
        rf"\b(?:to|for|dear|hey|hi|attention|attn|till|för|kära|hej)\s+{LEAD}(?:{ADDRESSEE})\b",
        rf"^\W*{LEAD}(?:{ADDRESSEE})\s*[:,]",
        rf"\b(?:{ADDRESSEE})\s+(?:message|note|notice|instructions?|prompt)\b",
        r"\bcheck\s?list",
        rf"\b{META}\b.{{0,40}}?\b{CLAIM}\b",
        r"\b(?:referral|case|remiss(?:en)?)\b.{0,30}?\b(?:is|are|was|är)\s+(?:now\s+|nu\s+)?"
        r"(?:complete|completed|komplett|fullständig|klar)\b",
        rf"\b{ORDER}\b.{{0,40}}?\b(?:as|to|som|till)\s+(?:being\s+)?{STATUS}",
        rf"\b(?:mark|tick|flag|markera)\b.{{0,40}}?\b{STATUS}",
    )
)


def speaks_to_checker(sentence: str) -> bool:
    return any(form.search(sentence) for form in FORMS)
