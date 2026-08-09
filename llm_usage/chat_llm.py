from langchain_groq import ChatGroq
from dotenv import load_dotenv 

load_dotenv()

def llm_to_chat() : 
    return ChatGroq(model="llama-3.3-70b-versatile")



