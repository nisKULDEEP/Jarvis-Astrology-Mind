from generator_template import generate_dataset


def llm(prompt: str) -> str:
    from some_llm_client import generate  # type: ignore

    return generate(prompt)


TASKS = [
    (
        "rag/data/vedas/uttara_kalamrita/uttara_kalamrita_significations.json",
        "List graha significations, deities, and special attributes with text citations from Uttara Kalamrita Chapters 2-3.",
    ),
    (
        "rag/data/vedas/uttara_kalamrita/uttara_kalamrita_planet_in_bhava.json",
        "Produce Sun–Ketu results across all houses referencing Chapters 4-6, ensuring literal translations and commentary.",
    ),
    (
        "rag/data/vedas/uttara_kalamrita/uttara_kalamrita_nakshatra_yogas.json",
        "Capture nakshatra-based yogas, omens, and karmic notes from later chapters with verse metadata.",
    ),
    (
        "rag/data/vedas/uttara_kalamrita/uttara_kalamrita_remedies.json",
        "Summarize prescribed remedial rites, mantra references, and austerities tied to graha afflictions per Uttara Kalamrita.",
    ),
]


if __name__ == "__main__":
    for path, task in TASKS:
        generate_dataset(path, task, llm)
