"""Synthetic dataset generators for Section 5 (Symbolic Reasoning: In-domain vs OOD)."""

from __future__ import annotations

import random

FIRST_NAMES = [
    "Elon", "Larry", "Sergey", "Bill", "Amy", "Phoebe", "Osvaldo", "Maybelle",
    "Shalonda", "Ka", "Sherrie", "Jamey", "Teressa", "Millicent", "Conception",
    "Sal", "Raymond", "Kristian", "Inga", "Elanor", "Ryan", "Shaunda", "Waldo",
    "Daniel", "Andree", "Audrie", "Dallas", "Roger", "Leah", "Jason", "Shawn",
    "Michael", "Olivia", "James", "Brandon", "Suzy", "Jean", "Tracy", "Stephen",
    "Gretchen", "Kelian", "Nissa", "Benny", "Ellen", "Marin", "Josh", "Sammy",
]

LAST_NAMES = [
    "Musk", "Page", "Brin", "Gates", "Brown", "Schmidt", "Friedman", "Gaga",
    "Smith", "Johnson", "Williams", "Jones", "Garcia", "Miller", "Davis",
    "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson",
    "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee",
    "Perez", "Thompson", "White", "Harris", "Sanchez", "Clark", "Ramirez",
]


def generate_last_letter_dataset(
    n: int = 200,
    num_words: int = 2,
    seed: int = 42,
) -> list[dict[str, str | int]]:
    """Generate Last Letter Concatenation samples (num_words=2 in-domain; 3, 4 OOD)."""
    if num_words < 2:
        raise ValueError("num_words must be >= 2")
    rng = random.Random(seed)
    pool = FIRST_NAMES + LAST_NAMES
    dataset: list[dict[str, str | int]] = []
    for idx in range(n):
        words = [rng.choice(FIRST_NAMES), rng.choice(LAST_NAMES)]
        while len(words) < num_words:
            words.append(rng.choice(pool))
        full_name = " ".join(words)
        answer = "".join(w[-1].lower() for w in words)
        dataset.append(
            {
                "id": idx,
                "num_words": num_words,
                "name": full_name,
                "question": f'Take the last letters of the words in "{full_name}" and concatenate them.',
                "answer": answer,
            }
        )
    return dataset


def generate_coin_flip_dataset(
    n: int = 200,
    num_flips: int = 2,
    seed: int = 42,
) -> list[dict[str, str | int]]:
    """Generate Coin Flip state-tracking samples (num_flips=2 in-domain; 3, 4 OOD)."""
    if num_flips < 1:
        raise ValueError("num_flips must be >= 1")
    rng = random.Random(seed)
    dataset: list[dict[str, str | int]] = []
    for idx in range(n):
        people = rng.sample(FIRST_NAMES, k=num_flips)
        clauses = ["A coin is heads up."]
        flip_count = 0
        for person in people:
            if rng.choice([True, False]):
                clauses.append(f"{person} flips the coin.")
                flip_count += 1
            else:
                clauses.append(f"{person} does not flip the coin.")
        clauses.append("Is the coin still heads up?")
        answer = "yes" if flip_count % 2 == 0 else "no"
        dataset.append(
            {
                "id": idx,
                "num_steps": num_flips,
                "actual_flips": flip_count,
                "question": " ".join(clauses),
                "answer": answer,
            }
        )
    return dataset
