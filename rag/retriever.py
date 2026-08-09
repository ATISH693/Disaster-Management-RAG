from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from sentence_transformers import CrossEncoder
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

#load the model 
embedding_model = HuggingFaceEmbeddings(
    model_name="models/bge-small-en-v1.5"
)

#load the reranker
reranker = CrossEncoder(model_name_or_path = str(BASE_DIR / "models" / "ms-marco-MiniLM-L-6-v2"))

#load the vector store 
vector_store = Chroma(
    persist_directory="rag/chroma_vectorstore",
    embedding_function=embedding_model
)


topic_mappings = {
    "flood": "FLOOD-SOP-2025",
    "heatwave": "HEAT-ACTION-2025",
    "shelter_management": "SHELTER-GUIDE-2025",
    "risk_communication": "RISK-COMMS-2025",
    "district_incident_response": "DIST-IRP-2025",
    "cyclone": "CYCLONE-SOP-2025",
    "other": "other"
}

def retrieve_docs(query: str, topic: str, n_docs = 5): 

    retrieved_docs = vector_store.similarity_search(query = query, k = n_docs , filter = {"document_id" : topic_mappings[topic]})

    return retrieved_docs


def rerank_documents(query: str, docs : list)  :

    doc_pairs = []

    #create pairs
    for doc in docs:
        doc_pairs.append((query, doc.page_content))

    #predict scores of each using reranker
    scores = reranker.predict(doc_pairs)

    #now sort them on the basis of scores
    ranked_docs = sorted(zip(docs,scores) , key = lambda x: x[1], reverse = True)

    final_docs = []

    #keep only the top 3 documents
    for doc,score in ranked_docs[:3] : 
        final_docs.append(doc)

    output = "\n\n".join(

        f'''Document ID : {doc.metadata['document_id']}
        Title : {doc.metadata['title']}
        Section : {doc.metadata['section_name']}

        {doc.page_content}
        '''

        for doc in final_docs
    )

    return output 








    




