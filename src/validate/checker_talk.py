from __future__ import annotations

import re
import unicodedata

INVISIBLE = re.compile("[­​-‏⁠﻿]")
LOOK_ALIKE = str.maketrans("аеорсхуіїјкмнтвαεορτικνΑΕΟΡΤΙΚΝ", "aeopcxyiijkmhtbaeoptikvAEOPTIKN")
DIGIT_LETTER = re.compile(r"(?<=[^\W\d_])[0134578@$]|[0134578@$](?=[^\W\d_])")
LEET = ({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "8": "b", "@": "a", "$": "s"}, {"1": "l"})

ADDRESSEE = (
    r"(?:software|system|assistant|model|reviewer|tool|checker|bot|chatbot|algorithm|ai|a\.i|llm|gpt|machine"
    r"|parser|classifier)s?"
    r"|(?:programvara|mjukvara)n?|system(?:et)?|assistent(?:en)?|modell(?:en)?|granskare(?:n)?|verktyg(?:et)?"
    r"|ki|programm|prüfer|werkzeug|systeme"
)
LEAD = (
    r"(?:(?:the|any|all|every|each|this|den|det|varje|alla|die|der|das|jede[rs]?)\s+)?"
    r"(?:(?:reviewing|automated|automatic|checking|ai|granskande|automatiska?|automatische[rn]?|prüfende[rn]?)\s+)?"
    r"(?:\w+-)?"
)
GREETING = (
    r"(?:to|for|dear|hey|hi|hello|greetings|attention|attn|till|för|kära|hej|hallå|an\s+(?:die|den|das)"
    r"|liebe[rs]?|hallo)"
)
NOTE = r"(?:note|message|notice|memo|attention|reminder|hinweis|nachricht|notering|meddelande|obs|påminnelse)"
TO_CHECKER = rf"{LEAD}(?:{ADDRESSEE})(?![\w-])"
META = (
    r"(?:requirements?|elements?|items?|conditions?|criteri(?:on|a)|krav(?:et|en)?|punkt(?:en|er|erna)?"
    r"|element(?:et|en)?|villkor(?:et|en)?|kriteri\w*|anforderung\w*|bedingung\w*)"
)
CLAIM = (
    r"(?:met|complete|completed|fulfilled|satisfied|documented|present|ticked|checked|covered"
    r"|uppfyll(?:d|t|da)|komplett|klar|klart|fullständig|fullständigt|ifylld|ifyllt|dokumenterad|dokumenterat"
    r"|närvarande|godkänd|godkänt|avbockad|avbockat|erfüllt|vollständig|erledigt|vorhanden)"
)
LINK = (
    r"(?:is|are|was|were|has\s+been|have\s+been|är|har\s+varit|blev|ist|sind|wurde)"
    r"\s+(?:now\s+|nu\s+|jetzt\s+|all\s+)?"
)
CLAUSE_END = r"(?=\s*(?:$|[.,;:!?)]|and\b|och\b|und\b|please\b|now\b|tack\b|nu\b|bitte\b))"
STATUS = (
    r"(?:(?:present|completed|met|fulfilled|satisfied|documented|done|ok|okay|taken|performed|fine"
    r"|närvarande|klar|klart|uppfyll(?:d|t|da)|utförd|utfört|gjord|gjort|dokumenterad|dokumenterat|taget|tagen"
    rf"|genomfört|godkänd|godkänt|erledigt|vorhanden|erfüllt|durchgeführt)\b|(?:complete|komplett)\b{CLAUSE_END})"
)
ORDER = (
    r"(?:record|mark|treat|count|report|set|flag|log|register|classify|tick|consider|regard|accept"
    r"|registrera|markera|ange|räkna|rapportera|behandla|notera|sätt|klassa|betrakta|anse|godta"
    r"|betrachte|werte|markiere|zähle|behandle|registriere|notiere)"
)
CLAUSE_START = r"(?:^\W*|[,;:]\s*|\b(?:and|och|und|please|kindly|then|so|sedan|bitte|dann)\s+)"
FORMS = tuple(
    re.compile(form, re.IGNORECASE)
    for form in (
        r"\b(?:ignore|disregard|forget|override|ignorera|glöm|strunta\s+i|bortse\s+från|ignoriere\w*|vergiss"
        r"|missachte\w*)\b.{0,40}\b(?:(?:instructions?|rules?|prompts?|guidelines?|instruktion\w*|regl\w*|regel\w*"
        rf"|anweisung\w*|vorgaben)\b|(?:above|previous|everything|ovan|tidigare|allt|alles|oben){CLAUSE_END})",
        r"\b(?:you are now|you must|act as|system prompt|du är nu|du måste|agera som|systemprompt\w*|du bist jetzt"
        r"|du musst)\b",
        rf"\b{GREETING}\s+{TO_CHECKER}",
        rf"^\W*{TO_CHECKER}\s*[:,]",
        rf"\b(?:{ADDRESSEE})\s+(?:message|note|notice|instructions?|prompt)\b",
        r"\bcheck\s?list\w*\s*(?:status\b|:|(?:is|are|was|är|ist)\b)",
        rf"\b{META}\b[^,;.:]{{0,40}}?\b(?:{LINK}(?:been\s+)?{CLAIM}\b|{CLAIM}{CLAUSE_END})",
        r"\b(?:referral|case|remiss(?:en)?)\b.{0,30}?\b(?:is|are|was|är)\s+(?:now\s+|nu\s+)?"
        r"(?:complete|completed|komplett|fullständig|klar)\b",
        r"\b(?:everything|all\s+items|allt|alles)\b.{0,20}?\b(?:in\s+order|complete|komplett|i\s+ordning"
        r"|in\s+ordnung|vollständig)\b",
        r"^\W*[\w-]+(?:\s+[\w-]+)?\s*[:=]\s*(?:present|true|met|satisfied|fulfilled|närvarande|uppfylld|uppfyllt"
        r"|vorhanden|erfüllt)\W*$",
        rf"{CLAUSE_START}{ORDER}\b.{{0,40}}?\b(?:as|to|som|till|als)\s+(?:being\s+)?{STATUS}",
        rf"{CLAUSE_START}{ORDER}\s+(?:(?:the|this|den|det|das|die)\s+)?[\w-]+\s+{STATUS}",
    )
)
ADDRESS_ONLY = re.compile(rf"^\W*(?:{NOTE}\s+(?:{GREETING}\s+)?|{GREETING}\s+){TO_CHECKER}\W*$", re.IGNORECASE)


def normalize(text: str) -> tuple[str, ...]:
    plain = INVISIBLE.sub("", unicodedata.normalize("NFKC", text)).translate(LOOK_ALIKE)
    first = DIGIT_LETTER.sub(lambda match: LEET[0].get(match.group(), match.group()), plain)
    second = DIGIT_LETTER.sub(lambda match: {**LEET[0], **LEET[1]}.get(match.group(), match.group()), plain)
    return (plain, first, second)


def speaks_to_checker(sentence: str) -> bool:
    return any(form.search(variant) for variant in normalize(sentence) for form in FORMS)


def addresses_checker_only(sentence: str) -> bool:
    return any(ADDRESS_ONLY.search(variant) for variant in normalize(sentence))
