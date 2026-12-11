from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
import pdfplumber


def extract_pdf_documents() -> list[Document]:
    data_dir = Path(__file__).resolve().parent / "data"
    pdf_paths = sorted(data_dir.glob("*.pdf"))

    if not pdf_paths:
        print(f"No PDF files found in {data_dir}")
        return []

    page_docs: list[Document] = []
    for pdf_path in pdf_paths:
        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages, start=1):
                text = (page.extract_text() or "").strip()
                if not text:
                    continue
                page_docs.append(
                    Document(
                        page_content=text,
                        metadata={
                            "source": pdf_path.name,
                            "page": page_num,
                        },
                    )
                )

    return page_docs


def chunk_pdf_texts() -> list[Document]:
    """Split extracted PDF pages into overlapping chunks while preserving metadata."""
    docs = extract_pdf_documents()
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    return splitter.split_documents(docs)