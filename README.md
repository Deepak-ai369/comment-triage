# comment_triage

Sort the comments under a brand's Instagram, Facebook or Threads posts into the ones
that are asking to buy, the ones asking a question, and the ones that are spam or
trolling. Replying to all three the same way wastes the first, which is the only one
that pays.

Input is a comment export (JSON). Output is the same comments grouped, with the words
that decided each call, so a wrong sort is fixed by changing a rule rather than by
retraining anything.

## Run it

```bash
python3 comment_triage.py comments.json
python3 comment_triage.py --selftest
```

Input shape:

```json
[{"author": "priya_k", "text": "How much is this and do you ship to Pune?", "tags": []}]
```

## What it does

- **buyer** - price, order, link, DM, size, delivery, COD, availability. Two signals is
  high confidence, one is medium.
- **question** - a question the post may already answer. Worth one reply, not a DM.
- **spam** - follow-for-follow, promo-in-bio, guaranteed-returns phrasing. Spam wins over
  a buying word, because "how much? click the link in bio" is not a customer.
- **troll** - hostile, no buying signal.
- **noise / other** - too short to answer, or nothing to act on.

The report prints the reason for each row, e.g. `buying signal: how much, ship`, so a
human can audit a batch without reading the code.

## Limits

Rule based on purpose. It reads English phrasing, so Hinglish and emoji-only comments
land in `other` rather than being guessed at, and the phrase lists are the tuning
surface. That is deliberate: a wrong buyer call in a reply queue costs a brand more
than an `other` that a human reads in a second.

## Why I wrote it

A comment-led seller answers in public, which is where the trust is, but the queue mixes
customers with noise. Sorting first means the buyers get a reply in minutes and the spam
gets hidden.

Python 3 standard library only, no dependencies.

Deepak Adhikari - https://deepak-ai369.github.io
