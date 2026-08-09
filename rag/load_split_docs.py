import re
from langchain_core.documents import Document 
from pathlib import Path 
from langchain_text_splitters import MarkdownHeaderTextSplitter


def get_documents(path: Path) -> list[Document] :

    docs = []


    #read each file from the folder and create a Document object 
    for file_name in path.iterdir() : 

        with open(path / file_name.name , "r" , encoding = "utf-8") as file : 
            content = file.read()

        docs.append(Document(page_content = content , metadata = {"file_name": file_name.name}))



    #split each doc object into smaller chunks
    final_docs = [] 

    splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on= [ ("#" , "title"), ("##" , "section_name") ]
    )

    for doc in docs : 

        document_id = re.search(r"Document ID:\s*(.*)", doc.page_content).group(1)

        split_docs = splitter.split_text(doc.page_content) 

        #1 contains title so further than that
        for d in split_docs[1:] : 
            d.metadata["document_id"] = document_id
            d.metadata["file_name"] = doc.metadata["file_name"]
            d.metadata["department"] = "Synthetic District Disaster Management Cell" 
            d.metadata["last_updated"] = "30 July 2026" 
            d.metadata["source_type"] = "Training Synthetic"
            d.metadata["intended_user"] = "District officials and technical teams"

        final_docs.extend(split_docs[1:])


    return final_docs




    




    

