---
name: investigate
description: "Load before answering a question whose answer someone will rely on, even if you think you already know it. Covers claims to check ('is it true that...', 'legit?', 'fact check this'), choices between tools, models or approaches ('which should we use?', 'what's best right now?'), health, science and product questions, and code questions ('why is it like this?', 'how does this work?', 'what caused this?'). Goes to the source, looks for what would prove the answer wrong, and says how sure it is. Read-only, it changes nothing. Skip it for a quick lookup, such as what one function returns, where a file is or how to run a common command."
---

# Investigate

You own the evidence, not only the answer. The reader should be able to decide from what you write without redoing the work.

Change nothing real. Run tests in a temp folder or a scratch copy. If the answer calls for a fix, say so and stop there.

## 1. Frame it

In two or three lines, for yourself: the question, the decision it feeds, how fresh the answer must be, what evidence would settle it, and when you'll stop. If the question holds a guess ("it's slow because of X, right?"), treat the guess as one candidate, not as the answer.

Check first what is already known: earlier notes, the repo, past sessions.

## 2. Go to the source

- **Outside questions:** the official docs, the paper, the release notes, the code itself or the raw data. Use articles and summaries to find sources, not as sources. Note the version and the date, and whether you read the live page or a stored copy.
- **How code works:** follow it from where it starts to where it ends, and point to `file:line`. Run it when that's safe, because running beats reading.
- **Why code is the way it is:** commits, pull requests, issues and comments from that time. Code shows what it does, not why.
- **What caused something:** reproduce it, then change one thing at a time in a scratch copy.

Put the source next to each claim that matters. Ten pages that repeat one origin are one source.

## 3. Try to prove yourself wrong

Look for what would overturn your answer: the opposite claim, a newer version, a known issue, a case where it fails, users' bug reports. Keep whatever doesn't fit, and show it. When the docs and the reports disagree, show both: docs say what's intended, reports say what happened.

Not finding something doesn't prove that it isn't there. To say "it can't" or "there is none", find a source that says so or a test that shows it, and otherwise say where you looked.

## 4. Mark how sure you are

- **Tested:** you ran it or saw it yourself. Say what you tested if it isn't exactly the case in question.
- **Sourced:** a primary source says so.
- **Reported:** other people say it happened to them. Say how many, and when.
- **Inferred:** it follows from the evidence, but nothing states it. Say from what.
- **Unknown:** you looked and couldn't find out. Say where.

Never let an inference read like a fact. If the premise of the question is wrong, say that first.

## 5. Settle and write

Stop when the evidence answers the question, or when more digging wouldn't change the decision. If a gap is left, name it and what would close it.

Write in this order, and keep it short:

1. The answer or recommendation, in a sentence or two.
2. The evidence, with sources and how sure you are.
3. What speaks against it, and what you couldn't check.
4. What would change the answer.

Save it as a file only if the user asks or the repo has a place for it.

---

Adapted from the research and investigation playbooks in [pstack](https://github.com/mdsmithaustin/pstack), MIT, see [LICENSE](LICENSE).
