from app.answer_match import answer_matches


def test_normalize_case_and_punctuation() -> None:
    assert answer_matches("Paris.", "paris")


def test_alternate_answers() -> None:
    assert answer_matches("USA", "United States|USA")


def test_not_exact_but_close_tokens() -> None:
    assert answer_matches(
        "mitochondria powerhouse cell",
        "Mitochondria is the powerhouse of the cell",
    )


def test_clearly_wrong() -> None:
    assert not answer_matches("Berlin", "Paris")