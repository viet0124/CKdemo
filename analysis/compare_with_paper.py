# Wei et al. Appendix B, Tables 2, 4, 5. Percent correct, PaLM 540B.
REFERENCE = {
    ("gsm8k", 0): (17.9, 56.9, "Table 2"),
    ("commonsenseqa", 0): (78.1, 79.9, "Table 4"),
    ("last_letter", 2): (7.6, 99.4, "Table 5"), ("last_letter", 3): (0.2, 94.8, "Table 5"),
    ("last_letter", 4): (0.0, 63.0, "Table 5"),
    ("coin_flip", 2): (98.1, 100.0, "Table 5"), ("coin_flip", 3): (49.3, 98.6, "Table 5"),
    ("coin_flip", 4): (54.8, 90.2, "Table 5")}


def comparison(pairs):
    for row in pairs:
        ref = REFERENCE.get((row["bench"], row["length"]))
        if ref:
            standard, cot, table = ref
            yield dict(**row, paper_model="PaLM 540B", paper_source=table, paper_standard=standard,
                       paper_cot=cot, paper_gain_pp=cot-standard,
                       difference_gain_pp=row["gain_pp"]-(cot-standard) if row["complete"] else None)
