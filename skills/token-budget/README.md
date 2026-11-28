# token-budget

Audit where an agent fleet's tokens go, rank fixes, and run a repeatable before/after check. Stdlib Python 3.9+; uses tiktoken when installed, else chars/4.

```bash
python3 scripts/snapshot_compare.py snapshot --include-untimed --out baseline.json
python3 scripts/audit.py --include-untimed --out-json audit.json --out-md fixes.md
python3 scripts/snapshot_compare.py compare before.json after.json --out diff.json
python3 scripts/count_tokens.py --by tool path/to/transcript.jsonl
```
See SKILL.md for the recipe.
