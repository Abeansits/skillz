---
name: refactor
description: Restructure a file, function or module without changing what it does. Use when asked to refactor, clean up, simplify, split, untangle, rename or move existing code. Not for adding features or fixing bugs, and not for a long-running overhaul of a whole repo (use codebase-entropy-reduction for that, if it's installed).
---

# Refactor

The structure changes. The behavior does not.

If you find a bug or a missing feature on the way, leave it as it is, write it down and tell the user. Fixing it in the same change makes it impossible to prove that nothing else moved.

## 1. Pin the behavior

Before you touch the structure, have a check that fails if the behavior changes.

- Read the code and everything that calls it. Search strings, config, docs and scripts too, not only imports.
- Use the existing tests if they cover what callers rely on. Otherwise write a small test, or a script that records today's output for realistic inputs, including empty and broken ones.
- Prove that the pin works: break the code on purpose in two or three places, watch the pin fail each time, then undo the breaks.
- Commit the pin on its own while it passes. No later step changes what it expects. If you find a case that it misses, add that case in its own commit, recorded from the old code.

A type check, a linter or "it compiles" is not a pin. If you can't pin the behavior, say so before you go on.

## 2. Name the target

Write two or three lines: what makes the code hard to follow today, and what it would look like if you wrote it now. Aim for fewer branches, fewer layers and names from the problem itself. Prefer data that can't hold an invalid state over checks for one.

If the new shape only adds a layer, stop. If several shapes would work and the change spans several files, show the user the options first.

## 3. Delete first

Remove dead code, wrappers with a single caller, repeated checks and leftovers before you build anything new. Run the pin, then commit. Often there is little to delete, so move on.

Code is dead when a search finds no use of it anywhere, including by name in a string. If people outside the repo may call it, ask.

## 4. Move in small steps

- Run the pin after every step. If it passes, commit. If it fails, undo the step.
- Move every caller and delete the old version in the same change. Leave no old and new version side by side.
- After a rename, search for the old name everywhere, including text and docs.
- Take back any change that only "might help".

## 5. Prove it

Run the pin against the finished code. Then run the old version (from git) and the new one on many varied inputs, random ones if you can, and compare the outputs. The pin only knows the cases you thought of. Last, use the real thing once the way a person would.

If the pin fails, the behavior changed. Fix the code, never the pin. Leave the pin in the repo as a test unless the user says otherwise.

## 6. Keep it only if it reads better

Can someone new now answer "where does this come from?" and "what can change it?" faster than before? If not, take the change back. "This code is fine as it is" is a good result.

## Report

In a few lines: what changed shape, what pinned it, how you proved it, what you took back, and any bugs you found and left alone.

---

Adapted from the refactoring playbook in [pstack](https://github.com/mdsmithaustin/pstack), MIT, see [LICENSE](LICENSE).
