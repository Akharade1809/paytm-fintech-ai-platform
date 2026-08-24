from disclosure_snippets import DISCLOSURE_SNIPPETS
from disclosure_ledger import create_record, verify_record


DISCLOSURE_RULES = {
    "input_cost_assumption": [
        "input costs",
        "margins",
    ],
    "litigation": [
        "litigation",
        "vendor contract",
    ],
    "customer_concentration": [
        "top three customers",
        "revenue",
    ],
    "demand_macro_uncertainty": [
        "demand recovery",
        "macro uncertainty",
    ],
    "capex": [
        "capital expenditure",
    ],
    "regulatory_compliance": [
        "regulatory notice",
        "data-localization",
        "regulator",
    ],
}


def extract_disclosures(snippets):
    results = []

    for snippet in snippets:
        snippet_lower = snippet.lower()

        for disclosure_type, keywords in DISCLOSURE_RULES.items():
            if all(keyword.lower() in snippet_lower for keyword in keywords):
                record = create_record(
                    disclosure_type,
                    snippet,
                )

                record["verified"] = verify_record(record)

                results.append(record)
                break

    return results


if __name__ == "__main__":
    results = extract_disclosures(DISCLOSURE_SNIPPETS)

    print("Disclosure Extraction Results")

    for result in results:
        print(
            f"{result['disclosure_type']} | "
            f"verified={result['verified']} | "
            f"sha256={result['sha256']} | "
            f"{result['source']}"
        )