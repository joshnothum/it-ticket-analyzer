# clusters.md — Intentional Duplicate Clusters

> Ground truth for similarity search verification and demo narration.
> Populated after running `make seed`.

---

## Exact Duplicate Pairs (expected similarity > 0.90)

These ticket pairs describe the **same underlying problem** using completely different wording.

### Pair 01
- `TKT-????`: _fill after seed_
- `TKT-????`: _fill after seed_
- Expected similarity: > 0.90

*(Add pairs here after running `make seed` and reviewing `data/seed_tickets.json`)*

---

## Near-Duplicate Groups (expected similarity 0.75 – 0.90)

These groups share the **same root cause** but present with different symptoms.

### Group 01
- `TKT-????`: _fill after seed_
- `TKT-????`: _fill after seed_
- `TKT-????`: _fill after seed_
- Expected similarity: 0.75 – 0.90

*(Add groups here after running `make seed`)*

---

## Notes

- Similarity score = `1 - cosine_distance` (ChromaDB output)
- Scores < `SIMILARITY_THRESHOLD` (default 0.75) are filtered from API results
- Use these clusters to narrate the demo: submit one ticket, expect its pair/group to surface
