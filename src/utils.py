def summarize_results(results):
    if not results:
        return "No insights found."

    summary = []

    for r in results:
        summary.append(f"- {r['drug_inn']} ({r['indication']}): {r['text'][:100]}...")

    return "\n".join(summary)