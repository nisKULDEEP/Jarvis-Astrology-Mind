from generator_template import generate_dataset


def llm(prompt: str) -> str:
    from some_llm_client import generate  # type: ignore

    return generate(prompt)


TASKS = [
    (
        "rag/data/vedas/phaladeepika/phaladeepika_house_results.json",
        "Compile the twelve house results with Sanskrit citations from Phaladeepika Chapters 5-14, including traditional effects and commentary.",
    ),
    (
        "rag/data/vedas/phaladeepika/phaladeepika_planet_in_house.json",
        "Generate classical interpretations for Sun–Ketu traversing all houses per Phaladeepika Chapters 15-24 (144 records).",
    ),
    (
        "rag/data/vedas/phaladeepika/phaladeepika_strengths.json",
        "Summarize bala considerations (Shadbala, Upagraha, avasthas) citing Chapters 2-3.",
    ),
    (
        "rag/data/vedas/phaladeepika/phaladeepika_yogas.json",
        "Capture key Raja, Arishta, and Dhana yogas with verses and literal translations from Chapters 25-30.",
    ),
    (
        "rag/data/vedas/phaladeepika/phaladeepika_marriage_sections.json",
        "Document marriage-related judgments (Chapter 11) with required schema fields and strict adherence to textual commentary.",
    ),
]


if __name__ == "__main__":
    for path, task in TASKS:
        generate_dataset(path, task, llm)
