from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class SourceDocument:
    doc_id: str
    title: str
    text: str


class MarkdownKnowledgeLoader:
    def __init__(self, directory: Path) -> None:
        self.directory = directory

    def load(self) -> list[SourceDocument]:
        # This loader reads Markdown files from the local knowledge base.
        # We use local files here so the ingestion concepts are easy to learn
        # before introducing S3, SharePoint, Confluence, or document parsers.
        documents: list[SourceDocument] = []
        for path in sorted(self.directory.glob("*.md")):
            documents.append(
                SourceDocument(
                    doc_id=path.stem,
                    title=self._title_for(path),
                    text=path.read_text(encoding="utf-8"),
                )
            )
        return documents

    def _title_for(self, path: Path) -> str:
        # Deriving a title from the file name is a simple fallback.
        # Pitfall in real systems: missing titles and weak metadata make
        # retrieval, filtering, and citations much harder later on.
        raw = path.stem.replace("-", " ").replace("_", " ").strip()
        return raw.title()
