import os
import streamlit as st
from datetime import datetime
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_community.tools import DuckDuckGoSearchResults
from langchain.agents import Tool, AgentExecutor
from langchain.agents.format_scratchpad import format_to_openai_function_messages
from langchain.agents.output_parsers import OpenAIFunctionsAgentOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.utils.function_calling import convert_to_openai_function

load_dotenv()

# ============= Agent =============
class ConversationalBot:
    def __init__(self):
        if not os.getenv("OPENAI_API_KEY"):
            raise ValueError("OPENAI_API_KEY not found in .env file")
        
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7, timeout=30)
        
        search_tool = DuckDuckGoSearchResults(max_results=5, backend="auto")
        
        self.tools = [
            Tool(
                name="web_search",
                func=search_tool.run,
                description="Search the web for current information, recent news, or facts."
            )
        ]
        
        self.llm_with_tools = self.llm.bind(
            functions=[convert_to_openai_function(t) for t in self.tools]
        )
        
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a helpful AI assistant with web search capabilities.

- Answer general knowledge questions directly
- Use web_search only for recent/current information
- Be conversational and friendly
- Keep responses clear and concise"""),
            MessagesPlaceholder(variable_name="chat_history", optional=True),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])
        
        self.agent = (
            {
                "input": lambda x: x["input"],
                "agent_scratchpad": lambda x: format_to_openai_function_messages(
                    x.get("intermediate_steps", [])
                ),
                "chat_history": lambda x: x.get("chat_history", []),
            }
            | self.prompt
            | self.llm_with_tools
            | OpenAIFunctionsAgentOutputParser()
        )
        
        self.executor = AgentExecutor(
            agent=self.agent,
            tools=self.tools,
            verbose=False,
            max_iterations=3,
            max_execution_time=20,
            handle_parsing_errors=True,
            early_stopping_method="generate"
        )
    
    def run(self, user_input: str, history: list = None) -> str:
        try:
            chat_history = []
            if history:
                for msg in history[-8:]:
                    if msg["role"] == "user":
                        chat_history.append(HumanMessage(content=msg["content"]))
                    elif msg["role"] == "assistant":
                        chat_history.append(AIMessage(content=msg["content"]))
            
            response = self.executor.invoke({
                "input": user_input,
                "chat_history": chat_history
            })
            
            output = response.get("output", "")
            
            if not output:
                fallback = self.llm.invoke([
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": user_input}
                ])
                return fallback.content
            
            return output
            
        except Exception as e:
            try:
                fallback = self.llm.invoke([
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": user_input}
                ])
                return fallback.content
            except:
                return "Sorry, I'm having trouble right now. Please try again."


# ============= UI with Chat History =============
st.set_page_config(page_title="AI Chatbot", page_icon="🤖", layout="wide")

# Initialize
if "agent" not in st.session_state:
    try:
        st.session_state.agent = ConversationalBot()
    except Exception as e:
        st.error(f"Error: {e}")
        st.info("Add OPENAI_API_KEY to your .env file")
        st.stop()

# Initialize chat sessions
if "chat_sessions" not in st.session_state:
    st.session_state.chat_sessions = []
    st.session_state.current_session_id = 0
    st.session_state.messages = []

# Sidebar for chat history
with st.sidebar:
    st.header("Chat History")
    
    if st.button("New Chat", use_container_width=True, type="primary"):
        # Save current chat only if it has messages AND hasn't been saved yet
        if st.session_state.messages:
            # Check if this session is already saved
            session_exists = any(
                s["id"] == st.session_state.current_session_id 
                for s in st.session_state.chat_sessions
            )
            
            if not session_exists:
                first_message = st.session_state.messages[0]["content"][:50]
                st.session_state.chat_sessions.append({
                    "id": st.session_state.current_session_id,
                    "title": first_message,
                    "messages": st.session_state.messages.copy(),
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
                })
        
        # Start new chat
        st.session_state.current_session_id += 1
        st.session_state.messages = []
        st.rerun()
    
    st.divider()
    
    # Display previous chats
    if st.session_state.chat_sessions:
        st.subheader("Previous Chats")
        
        # Use enumerate to get unique index
        for idx, session in enumerate(reversed(st.session_state.chat_sessions)):
            with st.container():
                col1, col2 = st.columns([4, 1])
                
                with col1:
                    # Button to load chat - use idx to ensure unique keys
                    if st.button(
                        f"💬 {session['title']}...",
                        key=f"chat_{idx}_{session['id']}",
                        use_container_width=True
                    ):
                        st.session_state.messages = session["messages"].copy()
                        st.session_state.current_session_id = session["id"]
                        st.rerun()
                
                with col2:
                    # Delete button - use idx to ensure unique keys
                    if st.button("🗑️", key=f"del_{idx}_{session['id']}"):
                        st.session_state.chat_sessions = [
                            s for s in st.session_state.chat_sessions 
                            if s["id"] != session["id"]
                        ]
                        st.rerun()
                
                st.caption(f"🕒 {session['timestamp']}")
                st.divider()
    else:
        st.info("No previous chats yet")
    
    st.divider()
    st.caption(f"Current messages: {len(st.session_state.messages)}")

# Main chat area
st.title("AI Chatbot")

# Welcome message
if not st.session_state.messages:
    st.info("Hi! Ask me anything. I can search the web for current information.")

# Display messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input
if prompt := st.chat_input("Type your message..."):
    # User message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Bot response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = st.session_state.agent.run(prompt, st.session_state.messages)
            st.markdown(response)
    
    st.session_state.messages.append({"role": "assistant", "content": response})
    st.rerun()