from generator_template import generate_dataset


def llm(prompt: str) -> str:
    from some_llm_client import generate  # type: ignore

    return generate(prompt)


TASKS = [
    (
        "rag/data/vedas/kalaprakasika/kalaprakasika_muhurta_fundamentals.json",
        "Outline the muhurtas for core samskaras (Upanayana, marriage, travel) using Kalaprakasika Chapters 1-5 with Sanskrit verses and commentary.",
    ),
    (
        "rag/data/vedas/kalaprakasika/kalaprakasika_marriage_muhurta.json",
        "Detail marriage muhurtas (Tithis, Nakshatras, Yogas, Karana) from Chapters 7-9, including dos/don'ts and citations.",
    ),
    (
        "rag/data/vedas/kalaprakasika/kalaprakasika_travel_muhurta.json",
        "Capture auspicious timings for journeys, coronations, and royal acts per Chapters 12-15.",
    ),
    (
        "rag/data/vedas/kalaprakasika/kalaprakasika_omens_and_remedies.json",
        "Provide omens, nyasa, and remedial rites tied to muhurta selection with chapter/verse meta-data.",
    ),
]


if __name__ == "__main__":
    for path, task in TASKS:
        generate_dataset(path, task, llm)
