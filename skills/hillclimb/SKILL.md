---
name: hillclimb
description: Improve one measurable number step by step, keeping only the changes that a fixed measurement proves. Use when asked to hill climb, optimize, tune or keep improving a speed, size, score, cost or pass rate toward a target, including runs left alone for hours. Not for a single known fix, and not for goals that nothing can measure.
---

# Hillclimb

One change, one measurement, keep it or undo it. Never stack untested changes, and never claim a win from reading the code.

## 1. Agree on the climb

Settle these before the first change. Use the user's numbers where they gave them, otherwise propose some and say so.

- **Metric:** one number, and whether up or down is better.
- **Real case:** an input that shows the actual problem. If nothing reproduces it, fix that first.
- **Target:** what counts as done, with a minimum number of attempts so that one lucky win doesn't end the run. Time the parts you can't change first, so that the target is reachable.
- **Cap:** the most attempts, time or money the run may use. Always set one. An unattended run without a cap can burn a whole week's usage.
- **Must not break:** the tests or checks that stay green throughout.

## 2. Build the measurement, then freeze it

- One command prints the metric. It also prints how much work was done and how many errors there were, because skipped work looks like a speedup.
- Run it several times unchanged. The spread is your noise, and a smaller gain than that is no gain. Use the median of several runs. On a busy machine, alternate the old and the new version in the same run.
- Try it on an easy case and on the real case. If it can't tell them apart, it measures the wrong thing.
- Commit it with the baseline number and a green run of the checks. From here on, don't edit the measurement, its inputs or the checks. If you must, start over with a new baseline. Adding a finer measurement beside it is fine, if you log it.
- If a model or a person could overfit to the test cases, hold some back and look at them only at the end.

## 3. Climb

Keep a log file next to the work, one row per attempt: number, idea, before, after, checks, kept or undone, note. Read it before each attempt, so that you don't repeat one and a new session can pick up.

For each attempt:

1. Name the cause you expect to remove, from a profile or from the code: "parse the file once, because it's parsed 40 times", not "try caching".
2. Make that one change.
3. Run the measurement and the checks.
4. Keep it only if the gain is bigger than the noise and every check is green. Commit it alone. Otherwise undo all of it, and save a near miss as a patch next to the log.
5. Log it either way.

If a result looks too good, find out why before you keep it. Correct and simple beat the number: undo a win that breaks something or that is too small for the code it adds, and keep a simplification that holds the number.

## 4. When it stalls

After about three misses in a row, change the kind of idea. Profile again, combine two near misses, reread the source or try something bolder.

## 5. Stop honestly

Stop at the target, at the cap, or when the ideas left aren't worth their cost. Say which one it was. Never move the target to meet it. At the end, run the measurement on the first and the last version once more, side by side, and report those numbers.

## Report

The metric from first to last with the change in percent and the noise, attempts kept and undone, one line per kept change, why you stopped, where the log is, and the best idea left.

---

Adapted from the hillclimb playbook and benchmark checklist in [pstack](https://github.com/mdsmithaustin/pstack), MIT, see [LICENSE](LICENSE).
