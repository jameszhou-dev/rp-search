#!/usr/bin/env python3
"""Extract all text from one or more PDF files."""

import re
import sys
import argparse
import pdfplumber


# ---------------------------------------------------------------------------
# Column-aware text extraction
# ---------------------------------------------------------------------------

def find_column_clusters(words: list) -> list[list]:
    """Cluster words by horizontal position, finding natural column split."""
    if not words:
        return []

    x0_values = sorted(set(w["x0"] for w in words))

    # Need at least some data to do meaningful clustering
    if len(x0_values) < 2:
        return [words]

    # Find the largest gap between consecutive x0 positions
    max_gap = 0
    best_split = None

    for i in range(1, len(x0_values)):
        gap = x0_values[i] - x0_values[i - 1]
        if gap > max_gap:
            max_gap = gap
            best_split = (x0_values[i - 1] + x0_values[i]) / 2

    # If we found a significant gap (>15pt), use it as the split
    if max_gap > 15:
        threshold = best_split
    else:
        # Otherwise, use median as threshold
        threshold = (x0_values[0] + x0_values[-1]) / 2

    left = [w for w in words if w["x1"] < threshold]
    right = [w for w in words if w["x0"] >= threshold]

    # If one side is empty or nearly empty, treat as single column
    if not left or not right or len(left) < 3 or len(right) < 3:
        return [words]

    return [left, right]


def words_to_text_with_spacing(words: list) -> str:
    """Reconstruct text from words, adding spaces based on position gaps."""
    if not words:
        return ""

    lines: list[list] = []
    current: list = [words[0]]

    # Group words into lines based on vertical position (within 3pt)
    for word in words[1:]:
        if abs(word["top"] - current[0]["top"]) <= 3:
            current.append(word)
        else:
            lines.append(current)
            current = [word]
    lines.append(current)

    # Process each line
    result = []
    for line in lines:
        sorted_line = sorted(line, key=lambda w: w["x0"])
        line_text = []

        for i, word in enumerate(sorted_line):
            # Add space before word if there's a gap from previous word
            if i > 0:
                prev_word = sorted_line[i - 1]
                gap = word["x0"] - prev_word["x1"]
                # If gap is > 2pt (roughly one character width), add space
                if gap > 2:
                    line_text.append(" ")

            line_text.append(word["text"])

        result.append("".join(line_text))

    return "\n".join(result)


def extract_page_text(page) -> str:
    """Extract text from one page, respecting multi-column reading order."""
    words = page.extract_words(x_tolerance=1, y_tolerance=1)
    if not words:
        return ""

    clusters = find_column_clusters(words)

    # Process each column independently, top-to-bottom
    column_texts = []
    for cluster in clusters:
        sorted_cluster = sorted(cluster, key=lambda w: (w["top"], w["x0"]))
        text = words_to_text_with_spacing(sorted_cluster)
        if text:
            column_texts.append(text)

    return "\n".join(column_texts)


def extract_text(path: str, page_numbers: bool = False) -> str:
    chunks = []
    with pdfplumber.open(path) as pdf:
        for i, page in enumerate(pdf.pages, start=1):
            text = extract_page_text(page)
            if text:
                if page_numbers:
                    chunks.append(f"--- Page {i} ---")
                chunks.append(text)
    return "\n".join(chunks)


# ---------------------------------------------------------------------------
# Abstract extraction
# ---------------------------------------------------------------------------

def extract_abstract(text: str) -> str | None:
    """Find and return the abstract section from research paper text."""
    end_pattern = (
        r"(?:"
        r"\n\s*(?:\d+\.?\s+)[A-Z]"
        r"|(?:Keywords?|Index Terms?)\s*[:\-—]"
        r"|\n\s*(?:Introduction|Background|Motivation|Related Work|"
        r"Methodology|Methods?|Results?|Conclusion|Acknowledgements?)"
        r"\s*\n"
        r"|\n[A-Z][A-Z ]{3,}\n"
        r")"
    )
    match = re.search(
        r"(?:^|\n)\s*(?:Abstract|ABSTRACT)\s*[:\-—]?\s*\n?\s*(.+?)(?="
        + end_pattern
        + r"|\Z)",
        text,
        re.DOTALL,
    )
    if not match:
        return None
    abstract = match.group(1).strip()
    abstract = re.sub(r"-\n", "", abstract)
    abstract = re.sub(r"\n+", " ", abstract)
    abstract = re.sub(r" {2,}", " ", abstract)
    return abstract


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Extract all text from PDF files.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python pdf-parse.py paper.pdf\n"
            "  python pdf-parse.py --abstract paper.pdf\n"
            "  python pdf-parse.py --pages paper.pdf\n"
            "  python pdf-parse.py *.pdf"
        ),
    )
    parser.add_argument("pdfs", nargs="+", metavar="PDF", help="PDF file(s) to parse")
    parser.add_argument("--pages",    action="store_true", help="Insert page separators")
    parser.add_argument("--abstract", action="store_true", help="Extract only the abstract")
    args = parser.parse_args()

    for path in args.pdfs:
        if len(args.pdfs) > 1:
            print(f"=== {path} ===\n")
        try:
            text = extract_text(path, page_numbers=args.pages)
            if args.abstract:
                abstract = extract_abstract(text)
                if abstract:
                    print(abstract)
                else:
                    print(f"Error: could not locate abstract in {path}", file=sys.stderr)
            else:
                print(text)
        except FileNotFoundError:
            print(f"Error: file not found: {path}", file=sys.stderr)
        except Exception as e:
            print(f"Error reading {path}: {e}", file=sys.stderr)
        if len(args.pdfs) > 1:
            print()


if __name__ == "__main__":
    main()
