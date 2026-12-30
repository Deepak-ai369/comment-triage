#!/usr/bin/env python3
"""comment_triage - which comments are buyers, which are noise, which to hide.

A brand selling in its comments gets three kinds of comment on every post:
someone asking how to buy, someone asking a question the post already answers,
and someone posting the same spam on forty accounts. Replying to all three the
same way wastes the first, which is the only one that pays.

This reads a comment export and sorts it, with the words that decided each call,
so a wrong sort can be fixed by changing a rule rather than retraining anything.

Usage:
    python3 comment_triage.py comments.json
    python3 comment_triage.py --selftest
"""
import argparse
import json
import re
import sys

BUYING = ("price", "how much", "cost", "buy", "order", "available", "link", "dm me",
          "size", "delivery", "shipping", "ship", "cod", "where can i", "interested", "book")
QUESTION = ("does it", "do you", "can i", "is it", "how do", "what is", "when", "where",
            "which", "why")
SPAM = ("follow for follow", "f4f", "check my page", "dm for promo", "buy followers",
        "crypto", "invest", "earn from home", "work from home", "click the link in bio",
        "100% guaranteed", "free giveaway")
TROLL = ("scam", "fake", "trash", "worst", "useless", "stupid", "idiot", "hate")
HANDLE = re.compile(r"@\w+")
URL = re.compile(r"https?://\S+")


def signals(text):
    """What in the comment points at each category."""
    lowered = (text or "").lower()
    found = {"buying": [], "question": [], "spam": [], "troll": []}
    for phrase in BUYING:
        if phrase in lowered:
            found["buying"].append(phrase)
    for phrase in QUESTION:
        if phrase in lowered:
            found["question"].append(phrase)
    for phrase in SPAM:
        if phrase in lowered:
            found["spam"].append(phrase)
    for phrase in TROLL:
        if phrase in lowered:
            found["troll"].append(phrase)
    return found


def classify(comment):
    """A category, a confidence and the reasons behind it."""
    text = comment.get("text") or ""
    found = signals(text)
    tags = comment.get("tags") or []
    reasons = []

    if len(found["spam"]) >= 1 or ("spam" in tags):
        reasons = ["spam phrase: %s" % found["spam"][0]] if found["spam"] else ["tagged spam"]
        if URL.search(text) and not found["buying"]:
            reasons.append("contains a link and asks for nothing")
        return "spam", "high", reasons

    if found["troll"]:
        return "troll", "medium", ["hostile word: %s" % found["troll"][0]]

    if found["buying"]:
        reasons = ["buying signal: %s" % ", ".join(found["buying"][:3])]
        if HANDLE.search(text):
            reasons.append("names an account, so it is addressed to someone")
        return "buyer", "high" if len(found["buying"]) > 1 else "medium", reasons

    if found["question"]:
        return "question", "medium", ["question word: %s" % found["question"][0]]

    if len(text.strip()) <= 3:
        return "noise", "low", ["too short to answer"]

    return "other", "low", ["no signal either way"]


def triage(comments):
    """Group comments by category, buyers first."""
    order = ["buyer", "question", "spam", "troll", "noise", "other"]
    grouped = {category: [] for category in order}
    for comment in comments:
        category, confidence, reasons = classify(comment)
        grouped[category].append({
            "author": comment.get("author") or "?",
            "text": comment.get("text") or "",
            "confidence": confidence,
            "reasons": reasons,
        })
    return grouped


def report(comments):
    grouped = triage(comments)
    lines = ["%d comment(s)." % len(comments)]
    for category in ("buyer", "question", "spam", "troll", "noise", "other"):
        rows = grouped[category]
        if not rows:
            continue
        lines.append("")
        lines.append("%s (%d):" % (category, len(rows)))
        for row in rows:
            lines.append("  @%-14s %-50s [%s] %s"
                         % (row["author"], row["text"][:50], row["confidence"],
                            "; ".join(row["reasons"])))
    return "\n".join(lines)


COMMENTS = [
    {"author": "priya_k", "text": "How much is this and do you ship to Pune?"},
    {"author": "growth_guru", "text": "check my page for free followers, 100% guaranteed"},
    {"author": "rahul", "text": "does it work on an iPhone 12?"},
    {"author": "anon42", "text": "this is a scam, fake product"},
    {"author": "meera", "text": "nice"},
    {"author": "sam", "text": "ok"},
    {"author": "dev_shah", "text": "Interested! DM me the link please"},
]


def selftest():
    grouped = triage(COMMENTS)
    assert [row["author"] for row in grouped["buyer"]] == ["priya_k", "dev_shah"], grouped["buyer"]
    assert [row["author"] for row in grouped["spam"]] == ["growth_guru"], grouped["spam"]
    assert [row["author"] for row in grouped["troll"]] == ["anon42"], grouped["troll"]
    assert [row["author"] for row in grouped["question"]] == ["rahul"], grouped["question"]
    assert [row["author"] for row in grouped["noise"]] == ["sam"], grouped["noise"]
    assert [row["author"] for row in grouped["other"]] == ["meera"], grouped["other"]

    # A buying question with two signals is high confidence, one is medium.
    assert grouped["buyer"][0]["confidence"] == "high", grouped["buyer"][0]
    assert grouped["buyer"][1]["confidence"] == "high", grouped["buyer"][1]

    # Spam wins over a buying word, because the spam phrase is the stronger signal.
    spammy = [{"author": "x", "text": "how much? click the link in bio for the price"}]
    assert classify(spammy[0])[0] == "spam", classify(spammy[0])

    text = report(COMMENTS)
    assert text.startswith("7 comment(s)."), text
    assert "buyer (2)" in text, text
    print("all checks passed")


def main(argv):
    if "--selftest" in argv:
        selftest()
        return 0
    parser = argparse.ArgumentParser(description="Sort comments into buyers, questions and noise.")
    parser.add_argument("path")
    args = parser.parse_args(argv[1:])
    with open(args.path, encoding="utf-8") as handle:
        print(report(json.load(handle)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
