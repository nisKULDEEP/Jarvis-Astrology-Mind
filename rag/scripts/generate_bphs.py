from generator_template import generate_dataset


def llm(prompt: str) -> str:
    """Placeholder LLM call.

    Replace `some_llm_client.generate` with your actual client.
    """
    from some_llm_client import generate  # type: ignore

    return generate(prompt)


TASKS = [
    (
        "rag/data/vedas/bphs/bphs_graha_core.json",
        "Generate Sun–Ketu graha core attributes from BPHS Ch. 3",
    ),
    (
        "rag/data/vedas/bphs/bphs_graha_nature.json",
        "Generate benefic/malefic, gender, caste, direction, cabinet, karakatva (BPHS Ch. 3)",
    ),
    (
        "rag/data/vedas/bphs/bphs_graha_strengths.json",
        "Generate uchcha/neecha/moolatrikona/digbala/shadbala summary",
    ),
    (
        "rag/data/vedas/bphs/bphs_house_results.json",
        "Generate houses 1-12 with sanskrit verses, translation, commentary",
    ),
    (
        "rag/data/vedas/bphs/bphs_house_lords.json",
        "Generate lordship effects (BPHS Ch. 24-25)",
    ),
    (
        "rag/data/vedas/bphs/bphs_aspects.json",
        "Generate graha drishti, special drishti",
    ),
    (
        "rag/data/vedas/bphs/bphs_planet_in_house.json",
        "Generate 108 classical results for Sun–Ketu × 12 houses",
    ),
]


if __name__ == "__main__":
    for path, task in TASKS:
        generate_dataset(path, task, llm)
