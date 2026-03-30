from dataclasses import dataclass


@dataclass(slots=True)
class Chunk:
    doc_id: str
    title: str
    chunk_id: str
    text: str


class TextChunker:
    def __init__(self, chunk_size: int, overlap: int) -> None:
        self.chunk_size = chunk_size
        self.overlap = overlap

    def split(self, doc_id: str, title: str, text: str) -> list[Chunk]:
        # This starter uses character-based chunking after whitespace cleanup.
        # We keep it simple so the chunking behavior is easy to inspect.
        #
        # Production pitfall: naive chunking can split tables, lists, or
        # sections in the middle and hurt retrieval quality. A stronger version
        # would chunk by headings, paragraphs, or semantic boundaries first.
        clean = " ".join(text.split())
        if not clean:
            return []

        chunks: list[Chunk] = []
        start = 0
        index = 0

        while start < len(clean):
            end = min(start + self.chunk_size, len(clean))
            chunk_text = clean[start:end]
            chunks.append(
                Chunk(
                    doc_id=doc_id,
                    title=title,
                    chunk_id=f"{doc_id}-chunk-{index}",
                    text=chunk_text,
                )
            )
            # Overlap helps preserve continuity between neighboring chunks.
            # Too much overlap creates redundancy; too little can lose context.
            if end == len(clean):
                break
            start = max(end - self.overlap, 0)
            index += 1

        return chunks
