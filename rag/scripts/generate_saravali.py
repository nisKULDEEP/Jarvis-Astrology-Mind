from generator_template import generate_dataset


def llm(prompt: str) -> str:
    from some_llm_client import generate  # type: ignore

    return generate(prompt)


TASKS = [
    (
        "rag/data/vedas/saravali/saravali_graha_natures.json",
        "Summarize the core graha natures, dignities, and temperaments for Sun–Ketu based strictly on Saravali Chapters 2-3.",
    ),
    (
        "rag/data/vedas/saravali/saravali_rashi_portraits.json",
        "Create rich descriptions for all 12 rashis with Sanskrit verses, IAST, translations, and interpretative commentary from Saravali Chapters 5-8.",
    ),
    (
        "rag/data/vedas/saravali/saravali_combustion_effects.json",
        "Document combustion, planetary avasthas, and friendships/enmities citing Saravali Chapters 10-12.",
    ),
    (
        "rag/data/vedas/saravali/saravali_special_yogas.json",
        "Produce classical yoga definitions (Rajayoga, Duryoga, benefic configurations) referencing Saravali Chapters 30-40.",
    ),
    (
        "rag/data/vedas/saravali/saravali_planet_in_rashi.json",
        "Generate 96 records covering Sun–Ketu placements across all 12 rashis with literal verses per Saravali Chapters 45-50.",
    ),
]


if __name__ == "__main__":
    for path, task in TASKS:
        generate_dataset(path, task, llm)
