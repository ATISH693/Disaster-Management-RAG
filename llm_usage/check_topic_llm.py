from langchain_groq import ChatGroq 
from dotenv import load_dotenv 
from pydantic import BaseModel, Field
from typing import Annotated, Literal
from langchain_core.prompts import PromptTemplate
from prompts_for_llm.prompt_for_check_topic import prompt

load_dotenv()

model = ChatGroq(
    model= "llama-3.1-8b-instant",
    temperature = 0
)

class output(BaseModel) :
    intent: Annotated[Literal["retrieve", "follow_up", "greetings", "out_of_scope"], Field(description = "The intent of the query.")]
    topic : Annotated[Literal["flood", "cyclone", "heatwave", "shelter_management", "risk_communication", "district_incident_response", "unsupported"], Field(description = "The Natural Calamity topic of the document.")]

prompt_for_topic = prompt

def check_topic_using_llm(query: str) : 

    prompt = PromptTemplate(
        template = prompt_for_topic, 
        input_variables = ["query"]
    )

    model_structured = model.with_structured_output(output) 

    chain = prompt | model_structured 

    ans = chain.invoke({"query" : query})

    return ans
