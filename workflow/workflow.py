from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate

from prompts_for_llm.prompt_for_chat_llm import prompt 
from llm_usage.check_topic_llm import check_topic_using_llm
from llm_usage.chat_llm import llm_to_chat
from rag.retriever import retrieve_docs, rerank_documents


chat_prompt = PromptTemplate(template = prompt, input_variables = ["chat_history" , "context" , "query"])

llm = llm_to_chat()

class DisasterChatbot :

    def __init__(self) : 
        self.chat_history = InMemoryChatMessageHistory() 

    def get_history(self) : 
        return self.chat_history.messages

    def clear_history(self) : 
        self.chat_history = InMemoryChatMessageHistory()

    def chat(self, query): 

        # get_topic and intent of the query
        response = check_topic_using_llm(query= query)

        parser = StrOutputParser()

        if response.intent == "retrieve" : 

            if response.topic == "unsupported" :

                llm_response = (
                    "I understand this is a disaster management question, but I don't "
                    "currently have documents related to this topic. "
                    "I can help with floods, cyclones, heatwaves, shelter management, "
                    "risk communication, and district incident response."
                )
                self.chat_history.add_message(HumanMessage(content=query))
                self.chat_history.add_message(AIMessage(content = llm_response))

                return llm_response

            docs = retrieve_docs(query, topic = response.topic)

            final_docs_str = rerank_documents(query, docs= docs)

            chain = chat_prompt | llm | parser

            llm_response = chain.invoke({"chat_history" : self.chat_history, "context" : final_docs_str, "query" : query})

            self.chat_history.add_message(HumanMessage(content=query))
            self.chat_history.add_message(AIMessage(content = llm_response))

            return llm_response


        elif response.intent in ["follow_up", "greetings"]:

            chain = chat_prompt | llm | parser
            
            llm_response = chain.invoke({"chat_history" : self.chat_history, "context" : "", "query" : query})

            self.chat_history.add_message(HumanMessage(content=query))
            self.chat_history.add_message(AIMessage(content = llm_response))

            return llm_response
             

        else :
            llm_response = (
                "I can only help with disaster management topics covered in my "
                "knowledge base, such as floods, cyclones, heatwaves, shelter "
                "management, risk communication, and district incident response."
            )
            self.chat_history.add_message(HumanMessage(content=query))
            self.chat_history.add_message(AIMessage(content = llm_response))
            
            return llm_response








