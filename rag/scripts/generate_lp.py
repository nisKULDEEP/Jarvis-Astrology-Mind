from generator_template import generate_dataset


def llm(prompt: str) -> str:
    from some_llm_client import generate  # type: ignore

    return generate(prompt)


TASKS = [
    (
        "rag/data/vedas/laghu_parashari/laghu_parashari_dasha_basics.json",
        "Summarize Vimshottari dasha principles, antar-dashas, and graha roles strictly from Laghu Parashari Chapters 1-2.",
    ),
    (
        "rag/data/vedas/laghu_parashari/laghu_parashari_house_lords.json",
        "Document effects of planetary ownerships for Ascendants Aries–Pisces referencing Chapters 3-7.",
    ),
    (
        "rag/data/vedas/laghu_parashari/laghu_parashari_special_rules.json",
        "Capture special adjudication rules (exchange, argala, dispositorship) with verses per Chapters 8-11.",
    ),
    (
        "rag/data/vedas/laghu_parashari/laghu_parashari_strengths.json",
        "Detail Shadbala-style considerations Laghu Parashari cites for graha strength evaluation.",
    ),
]


if __name__ == "__main__":
    for path, task in TASKS:
        generate_dataset(path, task, llm)
