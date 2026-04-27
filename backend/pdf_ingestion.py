from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter


def load_split_pdf(file_path: str):
    """Load a PDF resume and split it into semantic chunks for RAG."""
    loader = PyPDFLoader(file_path)
    documents = loader.load()

    # Larger chunks preserve more context per resume section (e.g. a full job entry)
    # Original was 100 chars which broke sentences mid-way, hurting retrieval quality
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks = text_splitter.split_documents(documents)
    return documents, chunks