from typing import Any


def format_query_results(query_results: dict[str, Any], show_similarity: bool) -> list[str]:
    """Format Chroma query results for Streamlit text output."""

    documents = query_results.get("documents", [[]])[0]
    metadatas = query_results.get("metadatas", [[]])[0]
    distances = query_results.get("distances", [[]])[0]

    if not (len(documents) == len(metadatas) == len(distances)):
        raise ValueError("Mismatched lengths for documents, metadatas, and distances lists in query_results.")

    results = []
    for i, (doc, metadata, distance) in enumerate(zip(documents, metadatas, distances), start=1):
        source = metadata.get("source", "Unknown Source")
        page_number = metadata.get("page")

        result_str = f"===== Result {i} =====\n"
        result_str += f"Source: {source}\n\n"
        result_str += f"Page: {page_number}\n\n"
        result_str += f"Content: {doc}\n"
        if show_similarity:
            result_str += f"Distance: {distance}\n\n"
        results.append(result_str)

    return results
