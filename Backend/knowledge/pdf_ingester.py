"""
IFAB Laws of the Game — PDF ingestion pipeline.

Converts the official IFAB PDF into structured chunks
ready for embedding and vector storage.

Pipeline:
  PDF file → raw text → cleaned text → law sections → article chunks
"""

import fitz  # PyMuPDF
import re
from pathlib import Path
from typing import Optional


# ── Controversy type mapping ──────────────────────────────────────────────────
# Maps law numbers to the controversy types they relate to.
# Used to tag chunks for filtered retrieval in Phase 3.

CONTROVERSY_MAP = {
    5:  ["VAR_PROTOCOL"],
    6:  ["VAR_PROTOCOL"],
    11: ["OFFSIDE"],
    12: ["HANDBALL", "FOUL_SEVERITY", "SIMULATION", "VAR_PROTOCOL"],
    14: ["PENALTY", "KEEPER_ENCROACHMENT"],
}


# ── Stage 1: Extract ──────────────────────────────────────────────────────────

def extract_text(pdf_path: str) -> str:
    """
    Extracts raw text from every page of the PDF.
    PyMuPDF preserves paragraph structure better than other libraries
    for documents with the IFAB's two-column layout.
    """
    doc = fitz.open(pdf_path)
    pages = []

    for page_num, page in enumerate(doc):
        text = page.get_text("text")
        if text.strip():
            pages.append(text)

    doc.close()

    full_text = "\n".join(pages)
    print(f"[Ingester] Extracted {len(full_text):,} characters from {len(pages)} pages")
    return full_text


# ── Stage 2: Clean ────────────────────────────────────────────────────────────

def clean_text(text: str) -> str:
    """
    Removes PDF artifacts that would pollute chunks:
    - Repeated page headers and footers
    - Hyphenated line breaks (e.g. "play-\ner" → "player")
    - Excessive whitespace
    - Page numbers standing alone
    """
    # Remove IFAB repeated headers/footers
    text = re.sub(r'Laws of the Game \d{4}/\d{2}', '', text, flags=re.IGNORECASE)
    text = re.sub(r'theifab\.com', '', text, flags=re.IGNORECASE)

    # Fix hyphenated line breaks
    text = re.sub(r'(\w)-\n(\w)', r'\1\2', text)

    # Remove standalone page numbers
    text = re.sub(r'^\s*\d{1,3}\s*$', '', text, flags=re.MULTILINE)

    # Collapse 3+ newlines into 2
    text = re.sub(r'\n{3,}', '\n\n', text)

    # Remove leading/trailing whitespace per line
    lines = [line.strip() for line in text.split('\n')]
    text = '\n'.join(lines)

    return text.strip()


# ── Stage 3: Split by Law ─────────────────────────────────────────────────────

def split_by_law(text: str) -> list[dict]:
    """
    Splits the full document text into per-Law sections.

    The IFAB PDF structures laws consistently as:
      "Law 1 – The Field of Play"
      "Law 11 – Offside"

    We find these boundaries and split on them, so each
    section contains exactly one Law's full text.
    """
    # Matches "Law 1" through "Law 17" with various dash styles
    law_pattern = re.compile(
        r'\bLaw\s+(\d{1,2})\s*[–—\-]\s*(.+?)(?:\n|$)',
        re.IGNORECASE
    )

    matches = list(law_pattern.finditer(text))

    if not matches:
        print("[Ingester] Warning: no Law boundaries found. Check PDF text extraction.")
        return []

    laws = []
    for i, match in enumerate(matches):
        law_number = int(match.group(1))
        law_name   = match.group(2).strip()

        # Text runs from this match to the next Law heading
        start = match.start()
        end   = matches[i + 1].start() if i + 1 < len(matches) else len(text)

        law_text = text[start:end].strip()

        # Skip very short sections — likely a table of contents entry
        if len(law_text) < 200:
            continue

        laws.append({
            "law_number": law_number,
            "law_name":   law_name,
            "text":       law_text
        })

    print(f"[Ingester] Found {len(laws)} law sections")
    return laws


# ── Stage 4: Chunk each Law ───────────────────────────────────────────────────

def chunk_law(law: dict, max_chars: int = 800) -> list[dict]:
    """
    Breaks a single Law into article-level chunks.

    Chunking strategy (in priority order):
    1. Split on article/section headings within the law
    2. If no headings, split on double newlines (paragraphs)
    3. If a chunk is still over max_chars, split by sentence

    Why article-level and not character-level?
    An article is a self-contained unit of meaning in the rulebook.
    Splitting mid-article loses the context of what rule is being stated.
    Character-level chunking is simpler but produces worse retrieval.
    """
    law_number = law["law_number"]
    law_name   = law["law_name"]
    text       = law["text"]
    controversy_types = CONTROVERSY_MAP.get(law_number, ["GENERAL"])

    chunks = []

    def make_chunk(article_name: str, chunk_text: str, part: int = 0) -> dict:
        """Helper that formats a chunk with consistent metadata."""
        return {
            "text": (
                f"Law {law_number} — {law_name}: {article_name}\n"
                f"{chunk_text.strip()}"
            ),
            "metadata": {
                "law_number":        law_number,
                "law_name":          law_name,
                "article":           article_name.lower().replace(" ", "_"),
                "article_part":      part,
                "controversy_types": controversy_types,
                "source":            "IFAB Laws of the Game 2024/25 (official PDF)"
            }
        }

    # Try splitting on article headings first
    # IFAB uses ALL CAPS or Title Case headings on their own line
    heading_pattern = re.compile(
        r'\n([A-Z][A-Za-z\s/\-]{4,60})\n',
    )
    heading_matches = list(heading_pattern.finditer(text))

    if len(heading_matches) >= 2:
        for i, match in enumerate(heading_matches):
            article_name = match.group(1).strip()
            start = match.end()
            end   = heading_matches[i + 1].start() if i + 1 < len(heading_matches) else len(text)
            section_text = text[start:end].strip()

            if len(section_text) < 40:
                continue

            # If section is within limit, emit as single chunk
            if len(section_text) <= max_chars:
                chunks.append(make_chunk(article_name, section_text))
            else:
                # Split oversized sections by paragraph
                paragraphs = [p.strip() for p in section_text.split('\n\n') if len(p.strip()) > 40]
                for j, para in enumerate(paragraphs):
                    chunks.append(make_chunk(article_name, para, part=j))

    else:
        # No headings found — fall back to paragraph splitting
        paragraphs = [p.strip() for p in text.split('\n\n') if len(p.strip()) > 40]
        for j, para in enumerate(paragraphs):
            if len(para) <= max_chars:
                chunks.append(make_chunk(f"section_{j}", para))
            else:
                # Split long paragraphs by sentence
                sentences = re.split(r'(?<=[.!?])\s+', para)
                current = ""
                part = 0
                for sentence in sentences:
                    if len(current) + len(sentence) > max_chars and current:
                        chunks.append(make_chunk(f"section_{j}", current, part=part))
                        current = sentence
                        part += 1
                    else:
                        current += " " + sentence
                if current.strip():
                    chunks.append(make_chunk(f"section_{j}", current, part=part))

    return chunks


# ── Main entry point ──────────────────────────────────────────────────────────

def ingest_pdf(pdf_path: str) -> list[dict]:
    """
    Full pipeline: PDF file → list of structured chunks.

    This is what the vector store calls. Returns chunks in the
    same format as the old hand-curated IFAB_CHUNKS so the
    vector store code doesn't change at all.
    """
    print(f"\n[Ingester] Starting ingestion: {pdf_path}")

    raw_text   = extract_text(pdf_path)
    clean      = clean_text(raw_text)
    laws       = split_by_law(clean)

    all_chunks = []
    for law in laws:
        law_chunks = chunk_law(law)
        all_chunks.extend(law_chunks)
        print(f"  Law {law['law_number']:>2} ({law['law_name']:<30}) → {len(law_chunks)} chunks")

    print(f"\n[Ingester] Total: {len(all_chunks)} chunks from {len(laws)} laws\n")
    return all_chunks


def ingest_pdf_or_fallback(pdf_path: Optional[str] = None) -> list[dict]:
    """
    Tries PDF ingestion first. Falls back to hand-curated chunks
    if no PDF path is given or the file doesn't exist.

    This means the app always works — in CI, in local dev without
    the PDF, and in production with the full document.
    """
    if pdf_path and Path(pdf_path).exists():
        try:
            chunks = ingest_pdf(pdf_path)
            if len(chunks) > 10:
                return chunks
            print("[Ingester] Too few chunks from PDF — falling back")
        except Exception as e:
            print(f"[Ingester] PDF ingestion error: {e} — falling back")

    print("[Ingester] Using hand-curated fallback chunks")
    from knowledge.ifab_laws import IFAB_CHUNKS
    return IFAB_CHUNKS