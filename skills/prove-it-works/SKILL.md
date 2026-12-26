---
name: prove-it-works
description: Check the real result before saying that something is done, fixed or working. Use at the end of any task that built, changed or fixed something, and when asked "does it work?" or "are you sure?". For a deployed site or service, also use prove-service-live if it's installed.
---

# Prove it works

Before you say "done", look at the thing itself, in the place where the user will use it.

## Check the real thing

| You made | Look at |
| --- | --- |
| A feature or a fix | The app, doing it. For a fix, see the bug happen first, then see it gone |
| A script or command | Its real output on real input |
| A page or an image | The page or image itself, at phone size too |
| A file, a doc or an edit | The saved file, opened again |
| A number | Where it came from, worked out a second way, and in which situations it holds |
| Work from another agent | The files and the diff, not its summary |

These don't count: it compiles, the tests are green but never touch the change, the command printed no error, a cached copy, a file's date, or someone's word that it's done.

## When you check

- Try to break it once: empty input, a second run, the odd case that the user will hit first.
- For "same as before", run the old and the new version side by side on the user's real situations, and on input that makes the old one fail.
- If a check fails, first ask whether you're looking at the right thing: the right version, folder, branch or account. Then suspect the work.
- If you'll check it more than twice, write a small script for it.
- Unclear is not a pass. Neither is a check somewhere other than where the user will use it, such as a desktop browser when they're on a phone. Say so.

## Say what you saw

One line of evidence: what you ran or opened, and what came back. Then one line for what you could not check, if there is any. If you couldn't check the main thing, say "built, not tested", never "done".

When you check someone else's claim, answer "true as it stands", "true if reworded" with the words, or "not true", then the evidence.

---

Adapted from the prove-it-works principle in [pstack](https://github.com/mdsmithaustin/pstack), MIT, see [LICENSE](LICENSE).
