import pytest

from src.result_formatting import format_query_results


def test_format_query_results_includes_source_page_content_and_distance() -> None:
    query_results = {
        "documents": [["The guideline text."]],
        "metadatas": [[{"source": "guidelines.pdf", "page": 4}]],
        "distances": [[0.125]],
    }

    results = format_query_results(query_results, show_similarity=True)

    assert results == [
        "===== Result 1 =====\n"
        "Source: guidelines.pdf\n\n"
        "Page: 4\n\n"
        "Content: The guideline text.\n"
        "Distance: 0.125\n\n"
    ]


def test_format_query_results_hides_distance_when_disabled() -> None:
    query_results = {
        "documents": [["The guideline text."]],
        "metadatas": [[{"source": "guidelines.pdf", "page": 4}]],
        "distances": [[0.125]],
    }

    results = format_query_results(query_results, show_similarity=False)

    assert "Distance:" not in results[0]


def test_format_query_results_rejects_mismatched_result_lengths() -> None:
    query_results = {
        "documents": [["one", "two"]],
        "metadatas": [[{"source": "guidelines.pdf", "page": 1}]],
        "distances": [[0.1, 0.2]],
    }

    with pytest.raises(ValueError, match="Mismatched lengths"):
        format_query_results(query_results, show_similarity=True)
