# query-rewrite-rag

Rule-based query rewriting for retrieval, no LLM needed: stopword dropping, synonym expansion, and multi-query splitting for compound questions. Retrieval is corpus-aware BM25 with real IDF, scored over the union of rewrites.

## Real output (python demo.py, 6 support-doc corpus)

```
Q: What is the cheapest laptop you have?
  base 'cheapest laptop' -> 'we offer inexpensive laptop deals for students' (1.49)
  multi ['cheapest laptop', 'cheapest laptop cheap inexpensive']
      -> 'we offer inexpensive laptop deals for students' (4.48)
Q: How can I fix my tap error?
  base 'fix tap error' -> 'how to repair a leaking tap' (1.59)
  multi ['fix tap error', 'fix tap error repair resolve bug issue']
      -> 'how to repair a leaking tap' (4.77)
Q: Can I get my money back?
  base 'get money back' -> 'we offer inexpensive laptop deals for students' (0.00)
  multi ['get money back', 'get money back refund']
      -> 'our return policy allows a refund within 30 days' (1.33)
Q: Are there any big data jobs and how do I buy movie tickets?
  base 'there any big data jobs buy movie tickets' -> 'buy tickets for the film festival' (3.18)
  multi ['there any big data jobs', 'buy movie tickets', 'there any big data jobs buy movie tickets large huge purchase order film']
      -> 'buy tickets for the film festival' (7.95)
```

## What the output shows

- Synonym expansion is what saves "Can I get my money back?": the base rewrite matches nothing (score 0.00 on the wrong doc), the expanded query adds "refund" and finds the policy doc.
- The "and" split (Q4) produces one focused query per clause plus one combined fallback.
- The synonym table is small and English-only (about 12 entries); extending it is the main lever. No stemming, so "laptops" does not match "laptop".

## Run

```
pip install -r requirements.txt
python demo.py
python -m pytest -q   # 8 tests
```
