import os
import streamlit as st
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_community.chat_message_histories import StreamlitChatMessageHistory
from langchain_community.tools import DuckDuckGoSearchResults
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import Tool
from langchain_core.runnables.history import RunnableWithMessageHistory

load_dotenv()

# ============= Agent Class =============
class ChatbotAgent:
    def __init__(self):
        """Initialize the chatbot agent with LLM, tools, and memory."""
        # Verify API key exists
        if not os.getenv("OPENAI_API_KEY"):
            raise ValueError("OPENAI_API_KEY not found in environment variables")
        
        # Initialize LLM with better settings
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.3,
            max_tokens=1000
        )
        
        # Initialize improved search tool
        search = DuckDuckGoSearchResults(
            max_results=5,
            backend="auto"
        )
        
        # Wrap in a Tool with better description
        search_tool = Tool(
            name="web_search",
            description="Search the web for current information, news, and facts. Use this when you need up-to-date information about recent events, products, prices, or any topic that requires current data. Input should be a clear, concise search query.",
            func=search.run
        )
        
        self.tools = [search_tool]
        
        # Initialize message history
        self.message_history = StreamlitChatMessageHistory(key="chat_messages")
        
        # Create agent
        self.agent_executor = self._create_agent()
    
    def _create_agent(self):
        """Create the agent executor with modern LangChain syntax."""
        try:
            # Create prompt template with better instructions
            prompt = ChatPromptTemplate.from_messages([
                ("system", """You are a helpful AI assistant with access to web search.

Instructions:
- For questions about recent events, news, or current information, use the web_search tool
- Use clear, specific search queries (e.g., "Apple news 2024" not just "Apple")
- After getting search results, provide a clear, concise answer
- If search results are irrelevant, try a different search query
- Do not make more than 3 search attempts for one question
- If you can answer from your knowledge without needing current info, do so directly

Be helpful, accurate, and concise."""),
                MessagesPlaceholder(variable_name="chat_history", optional=True),
                ("human", "{input}"),
                MessagesPlaceholder(variable_name="agent_scratchpad"),
            ])
            
            # Create the agent
            agent = create_tool_calling_agent(
                llm=self.llm,
                tools=self.tools,
                prompt=prompt
            )
            
            # Create agent executor with stricter limits
            agent_executor = AgentExecutor(
                agent=agent,
                tools=self.tools,
                verbose=False,
                handle_parsing_errors=True,
                max_iterations=4,
                max_execution_time=30,
                return_intermediate_steps=False,
                early_stopping_method="generate"
            )
            
            # Wrap with message history
            agent_with_history = RunnableWithMessageHistory(
                agent_executor,
                lambda session_id: self.message_history,
                input_messages_key="input",
                history_messages_key="chat_history",
            )
            
            return agent_with_history
            
        except Exception as e:
            raise RuntimeError(f"Failed to create agent: {str(e)}")
    
    def run(self, user_input: str) -> str:
        """
        Run the agent with user input.
        
        Args:
            user_input: The user's question or prompt
            
        Returns:
            The agent's response as a string
        """
        try:
            if not user_input or not user_input.strip():
                return "Please provide a valid input."
            
            # Run with error handling
            response = self.agent_executor.invoke(
                {"input": user_input},
                config={"configurable": {"session_id": "default"}}
            )
            
            output = response.get("output", "")
            
            # Check if agent hit max iterations
            if "Agent stopped due to max iterations" in str(response):
                return "I apologize, but I'm having trouble finding the right information. Could you rephrase your question or be more specific?"
            
            return output if output else "I couldn't generate a proper response. Please try rephrasing your question."
            
        except Exception as e:
            error_msg = str(e)
            if "max_iterations" in error_msg or "max iterations" in error_msg.lower():
                return "I apologize, but I couldn't complete that search efficiently. Could you try asking in a different way?"
            return f"I encountered an error: {error_msg}"
    
    def clear_memory(self):
        """Clear the conversation memory."""
        self.message_history.clear()


# ============= Streamlit UI =============
def main():
    # Page config
    st.set_page_config(
        page_title="Multi-Agent Chatbot",
        page_icon="##",
        layout="centered"
    )

    # Initialize session state for agent and chat history
    if "agent" not in st.session_state:
        try:
            with st.spinner("Initializing chatbot..."):
                st.session_state.agent = ChatbotAgent()
                st.session_state.messages = []
        except ValueError as e:
            st.error(f"{str(e)}")
            st.info("Please create a `.env` file with your `OPENAI_API_KEY`")
            st.code("OPENAI_API_KEY=your_key_here", language="bash")
            st.stop()
        except Exception as e:
            st.error(f"Failed to initialize agent: {str(e)}")
            st.stop()

    # Title and description
    st.title("Interactive Multi-Agent Chatbot")
    st.markdown("Ask me anything! I can search the web for latest information.")

    # Sidebar for controls
    with st.sidebar:
        st.header("Controls")
        
        if st.button("Clear Chat History", use_container_width=True):
            st.session_state.agent.clear_memory()
            st.session_state.messages = []
            st.rerun()
        
        st.markdown("---")
        st.markdown("### About")
        st.info("This chatbot uses **GPT-4o-mini** with web search capabilities.")
        
        st.markdown("---")
        st.markdown("### Stats")
        st.metric("Messages", len(st.session_state.messages))
        
        st.markdown("---")
        st.markdown("### Tips")
        st.markdown("""
        - Ask about recent news and events
        - Request product comparisons
        - Get current information
        - Ask for explanations
        """)

    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    if prompt := st.chat_input("Ask me anything..."):
        # Add user message to chat
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Get agent response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = st.session_state.agent.run(prompt)
                st.markdown(response)
        
        # Add assistant response to chat
        st.session_state.messages.append({"role": "assistant", "content": response})


if __name__ == "__main__":
    main()