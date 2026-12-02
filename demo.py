from rewrite import base_rewrite, expand, multi_query, retrieve

DOCS = ["we offer inexpensive laptop deals for students",
        "how to repair a leaking tap",
        "our return policy allows a refund within 30 days",
        "open positions in the data team",
        "buy tickets for the film festival",
        "shipping takes two business days"]

questions = ["What is the cheapest laptop you have?",
             "How can I fix my tap error?",
             "Can I get my money back?",
             "Are there any big data jobs and how do I buy movie tickets?"]
for q in questions:
    base = base_rewrite(q)
    mqs = multi_query(q)
    r_base = retrieve([base], DOCS, top=1)[0]
    r_multi = retrieve(mqs, DOCS, top=1)[0]
    print(f"Q: {q}")
    print(f"  base {base!r} -> {DOCS[r_base[0]]!r} ({r_base[1]:.2f})")
    print(f"  multi {mqs}")
    print(f"      -> {DOCS[r_multi[0]]!r} ({r_multi[1]:.2f})")
