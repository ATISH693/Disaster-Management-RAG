from llm_usage.check_topic_llm import check_topic_using_llm
from rag.retriever import rerank_documents
from langchain_core.documents import Document
from llm_usage.chat_llm import llm_to_chat
from prompts_for_llm.prompt_for_chat_llm import prompt 
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser


def topic_evaluation(query:str) : 

    topic = check_topic_using_llm(query)

    return topic.topic

def rank_evaluation(query:str , correct_docs: list[Document]) :
    
    final_docs_str = rerank_documents(query, docs = correct_docs)

    return final_docs_str

def llm_evaluation(query: str, correct_ranked_docs: str) :

    llm = llm_to_chat()
    chat_prompt = PromptTemplate(template = prompt, input_variables = ["chat_history" , "context" , "query"])
    parser = StrOutputParser()

    chain = chat_prompt | llm | parser 

    response = chain.invoke({"chat_history" : "" , "context" : correct_ranked_docs, "query" : query})

    return response









    


    

    

    
    

    

    