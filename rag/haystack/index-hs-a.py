from pathlib import Path
from pypdf import PdfReader
from haystack import Document
from haystack.components.preprocessors import DocumentSplitter
from haystack.document_stores.types import DuplicatePolicy
from haystack_integrations.document_stores.opensearch import (
    OpenSearchDocumentStore,
)
from haystack_integrations.components.embedders.huggingface_api import (
    HuggingFaceAPIDocumentEmbedder,
)

import time

store = OpenSearchDocumentStore(
    hosts="http://127.0.0.1:9200",
    index="skynet-hs-a",
    embedding_dim=1024,
    use_ssl=False,
    verify_certs=False,
)

splitter = DocumentSplitter(
    split_by="word",
    split_length=300,
    split_overlap=50,
)

embedder = HuggingFaceAPIDocumentEmbedder(
    api_type="text_embeddings_inference",
    api_params={"url": "http://192.168.0.169:6380"},
    token=None,
    batch_size=8,
)

files = sorted(Path("/opt/haystack/corpus").glob("*.pdf"))

if not files:
    raise RuntimeError("No se encontraron archivos PDF")

for path in files:
    start = time.monotonic()

    print(f"\n===== {path.name} =====", flush=True)

    reader = PdfReader(path)
    pages = []

    for i, page in enumerate(reader.pages, 1):
        pages.append(page.extract_text() or "")

        if i % 100 == 0:
            print(f"Extracted pages: {i}", flush=True)

    document = Document(
        content="\f".join(pages),
        meta={"file_name": path.name}
    )

    chunks = splitter.run(
        documents=[document]
    )["documents"]

    print(f"Pages: {len(pages)}", flush=True)
    print(f"Chunks: {len(chunks)}", flush=True)
    print(f"First metadata: {chunks[0].meta}", flush=True)

    for offset in range(0, len(chunks), 32):
        batch = chunks[offset:offset + 32]

        embedded = embedder.run(
            documents=batch
        )["documents"]

        store.write_documents(
            embedded,
            policy=DuplicatePolicy.OVERWRITE
        )

        print(
            f"Indexed: {min(offset+32, len(chunks))}/{len(chunks)}",
            flush=True
        )

    print(
        f"Completed in {time.monotonic()-start:.1f}s",
        flush=True
    )

print("INDEXING COMPLETED", flush=True)
