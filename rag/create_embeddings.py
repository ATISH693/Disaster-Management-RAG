from load_split_docs import get_documents 
from langchain_chroma import Chroma 
from pathlib import Path
from langchain_huggingface import HuggingFaceEmbeddings


# Load embedding model
embedding_model = HuggingFaceEmbeddings(
    model_name="../models/bge-small-en-v1.5"
)


path = Path(__file__).resolve().parent.parent / "docs"

documents = get_documents(path)

vector_store = Chroma.from_documents(documents = documents, persist_directory = "chroma_vectorstore", embedding = embedding_model)

print("done")





