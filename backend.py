from langgraph.graph import StateGraph,END,START
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from typing import TypedDict,Annotated,Literal
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import InMemorySaver
import os

## Load the dotenv file 
load_dotenv()

## Load the model from the gemini 

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY not found in .env file")

model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0.1,
    max_output_tokens=512,
    api_key=GOOGLE_API_KEY
)

## Create the state for it 

class basicchat(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

def chat_node(state:basicchat):
    messages = state['messages']
    response = model.invoke(messages)
    return {"messages": [response]}

graph=StateGraph(basicchat)

graph.add_node('chat_node',chat_node)

## Add the edges for the model 
graph.add_edge(START,'chat_node')
graph.add_edge('chat_node',END)

checkpointer = InMemorySaver()
chatbot = graph.compile(checkpointer=checkpointer)
