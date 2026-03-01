import streamlit as st
from chatbot import TalentScoutAssistant
from database import save_candidate_profile

# --- Page Configuration ---
st.set_page_config(
    page_title="TalentScout Hiring Assistant",
    page_icon="🕴️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# --- Custom CSS for Ultra-Professional UI ---
st.markdown("""
<style>
    /* Main Background & Text */
    .stApp {
        background-color: #f7f9fc;
        color: #1a202c;
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #2b6cb0;
        font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
        text-align: center;
    }
    
    .st-emotion-cache-1104k3o {
        max-width: 800px;
    }

    /* Chat Message Bubbles */
    .stChatMessage {
        padding: 1.5rem;
        border-radius: 12px;
        margin-bottom: 1rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    }
    
    /* User Message */
    .stChatMessage[data-testid="chat-message-user"] {
        background-color: #ebf8ff;
        border-left: 5px solid #3182ce;
    }
    
    /* Assistant Message */
    .stChatMessage[data-testid="chat-message-assistant"] {
        background-color: #ffffff;
        border-right: 5px solid #48bb78;
    }
    
    /* Avatar tweaks */
    .stChatMessage[data-testid="chat-message-assistant"] .st-emotion-cache-1c7y2kd {
        background-color: #48bb78;
    }
    
    .stChatMessage[data-testid="chat-message-user"] .st-emotion-cache-1c7y2kd {
        background-color: #3182ce;
    }
    
    /* Bottom Input Bar Override */
    .stChatInputContainer {
        border-radius: 15px;
        box-shadow: 0 0 10px rgba(0,0,0,0.05);
    }
</style>
""", unsafe_allow_html=True)

# --- App Header ---
st.title("TalentScout Hiring Assistant")
st.markdown("<p style='text-align: center; color: #4a5568;'>Hey there! 👋 I'm an AI assistant at TalentScout. I'll be guiding you through a quick and friendly preliminary chat so we can get to know you better!</p>", unsafe_allow_html=True)
st.divider()

# --- Session State Initialization ---
if "assistant" not in st.session_state:
    try:
        st.session_state.assistant = TalentScoutAssistant()
    except Exception as e:
        st.error(f"Failed to initialize AI Assistant. Please make sure your API key is correctly configured in the .env file. Error: {e}")
        st.stop()
        
if "messages" not in st.session_state:
    greeting = st.session_state.assistant.get_initial_greeting()
    # Adding an initial greeting using the backend logic
    st.session_state.messages = [{"role": "assistant", "content": greeting}]
    
if "is_concluded" not in st.session_state:
    st.session_state.is_concluded = False

# --- Display Chat History ---
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- Chat Input & Logic ---
if not st.session_state.is_concluded:
    if prompt := st.chat_input("Type your message here..."):
        
        # Display User Message
        with st.chat_message("user"):
            st.markdown(prompt)
            
        # Add to local UI state
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Check for exit command
        exit_keywords = ["quit", "exit", "bye", "stop", "end"]
        is_exit = any(word in prompt.lower().split() for word in exit_keywords)
        
        # Get Assistant Response
        with st.chat_message("assistant"):
            with st.spinner("Connecting to TalentScout AI..."):
                response_text = st.session_state.assistant.send_message(prompt)
                st.markdown(response_text)
                
        # Add to local UI state
        st.session_state.messages.append({"role": "assistant", "content": response_text})
        
        # Simple heuristic to determine if the conversation is ending naturally or forcefully
        if is_exit or ("thank" in response_text.lower() and "next step" in response_text.lower()):
            st.session_state.is_concluded = True
            
            # Save data to mock database
            with st.spinner("Saving your candidate profile to our secure database..."):
                extracted_data = st.session_state.assistant.get_structured_data()
                if extracted_data:
                    save_candidate_profile(extracted_data)
                    st.success("Your profile has been securely saved. Our recruitment team will review your application.")
                else:
                    st.warning("Could not fully extract your profile data, but the conversation was recorded.")
                
            st.rerun()

else:
    st.info("The screening process has concluded. Thank you for your time. You may safely close this tab.")
