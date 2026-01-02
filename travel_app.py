import streamlit as st
import google.generativeai as genai

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Travel AI", page_icon="✈️")
st.title("✈️ AI Travel Assistant")

# --- SIDEBAR ---
with st.sidebar:
    st.header("⚙️ Configuration")
    api_key = st.text_input("Enter Google Gemini API Key", type="password")

# --- CHAT HISTORY ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- DISPLAY CHAT ---
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --- MAIN LOGIC ---
if prompt := st.chat_input("Where to next?"):
    if not api_key:
        st.warning("⚠️ Please enter your API Key in the sidebar.")
        st.stop()

    # 1. Display User Message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. AUTO-DETECT MODEL
    try:
        genai.configure(api_key=api_key)
        
        # Find a Flash model automatically
        all_models = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
        my_model_name = next((m for m in all_models if "flash" in m), "models/gemini-1.5-flash-latest")
        
        # 3. Generate Response
        with st.chat_message("assistant"):
            model = genai.GenerativeModel(my_model_name.replace("models/", ""))
            
            # Request the stream
            response = model.generate_content(f"System: You are a helpful travel assistant.\nUser: {prompt}", stream=True)
            
            # --- THE FIX: EXTRACT TEXT FROM CHUNKS ---
            def stream_parser(response):
                for chunk in response:
                    if chunk.text:
                        yield chunk.text
            
            # Write the clean text
            full_response = st.write_stream(stream_parser(response))
            
            st.session_state.messages.append({"role": "assistant", "content": full_response})

    except Exception as e:
        st.error(f"Error: {e}")