from rewrite import base_rewrite, expand, multi_query, bm25_score, retrieve, tokenize


def test_base_drops_stopwords():
    assert base_rewrite("What is the best way to fix it?") == "best way fix"


def test_base_keeps_content_order():
    assert base_rewrite("How do I reset my account password") == "reset account password"


def test_expand_adds_synonyms():
    e = expand("fix the error")
    assert "repair" in e and "bug" in e and "fix" in e and "error" in e


def test_multi_query_splits_and():
    qs = multi_query("how to fix taps and where to buy parts")
    assert any("fix" in q and "taps" in q for q in qs)
    assert any("buy" in q and "parts" in q for q in qs)


def test_multi_query_no_duplicates():
    qs = multi_query("the the the")
    assert len(qs) == len(set(qs)) and all(qs)


def test_bm25_prefers_matching_doc():
    assert bm25_score("laptop", "laptop sale laptop") > bm25_score("laptop", "pizza recipe")


def test_retrieve_finds_synonym_doc():
    docs = ["affordable notebooks for college", "unrelated content entirely"]
    assert retrieve([expand("cheap laptops")], docs, 1)[0][0] == 0


def test_retrieve_respects_top():
    assert len(retrieve(["a b"], ["a", "b", "a b"], top=2)) == 2
