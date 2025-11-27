import streamlit as st
from agent import ChatbotAgent

# Page config
st.set_page_config(
    page_title="Multi-Agent Chatbot",
    page_icon="🤖",
    layout="centered"
)

# Initialize session state for agent and chat history
if "agent" not in st.session_state:
    try:
        st.session_state.agent = ChatbotAgent()
        st.session_state.messages = []
    except Exception as e:
        st.error(f"Failed to initialize agent: {str(e)}")
        st.stop()

# Title
st.title("Interactive Multi-Agent Chatbot")
st.markdown("Ask me anything! I can search the web for latest information.")

# Sidebar for controls
with st.sidebar:
    st.header("Controls")
    if st.button("Clear Chat History"):
        st.session_state.agent.clear_memory()
        st.session_state.messages = []
        st.rerun()
    
    st.markdown("---")
    st.markdown("### About")
    st.info("This chatbot uses GPT-4o-mini with web search capabilities powered by DuckDuckGo.")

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