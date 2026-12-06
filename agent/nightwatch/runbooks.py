"""The royal library: find the runbook notes that match an alert.

With PostgreSQL + pgvector and an embedding model, search is semantic.
Without them (tests, laptop demos), a keyword search over docs/runbooks works.
"""

import re
from pathlib import Path

WORD = re.compile(r"[a-z0-9]+")
STOP = {"the", "a", "an", "in", "of", "to", "and", "or", "is", "on", "for", "with"}


def _words(text: str) -> set[str]:
    return {w for w in WORD.findall(text.lower()) if w not in STOP and len(w) > 2}


def load_chunks(folder: Path) -> list[tuple[str, str]]:
    """Split every markdown runbook into sections: (runbook name, section text)."""
    chunks: list[tuple[str, str]] = []
    if not folder.exists():
        return chunks
    for path in sorted(folder.glob("*.md")):
        for section in re.split(r"\n(?=## )", path.read_text()):
            if section.strip():
                chunks.append((path.stem, section.strip()[:1500]))
    return chunks


class KeywordLibrary:
    def __init__(self, folder: Path) -> None:
        self.chunks = load_chunks(folder)

    def search(self, query: str, k: int = 3) -> list[str]:
        q = _words(query)
        scored = [(len(q & _words(text)), name, text) for name, text in self.chunks]
        scored = [s for s in scored if s[0] > 0]
        scored.sort(key=lambda s: s[0], reverse=True)
        return [f"[{name}] {text}" for _, name, text in scored[:k]]


class VectorLibrary:
    """pgvector search. Embeddings come through the gateway."""

    def __init__(self, pool, gateway, tenant_id: str) -> None:  # type: ignore[no-untyped-def]
        self.pool = pool
        self.gateway = gateway
        self.tenant_id = tenant_id

    async def index(self, chunks: list[tuple[str, str]]) -> None:
        async with self.pool.connection() as conn:
            await conn.execute("DELETE FROM runbook_chunks WHERE tenant_id = %s", (self.tenant_id,))
            for name, text in chunks:
                vec = await self.gateway.embed(text)
                await conn.execute(
                    "INSERT INTO runbook_chunks (tenant_id, runbook, chunk, embedding) "
                    "VALUES (%s, %s, %s, %s::vector)",
                    (self.tenant_id, name, text, str(vec)),
                )

    async def search(self, query: str, k: int = 3) -> list[str]:
        vec = await self.gateway.embed(query)
        async with self.pool.connection() as conn:
            cur = await conn.execute(
                "SELECT runbook, chunk FROM runbook_chunks WHERE tenant_id = %s "
                "ORDER BY embedding <=> %s::vector LIMIT %s",
                (self.tenant_id, str(vec), k),
            )
            rows = await cur.fetchall()
        return [f"[{r[0]}] {r[1]}" for r in rows]
