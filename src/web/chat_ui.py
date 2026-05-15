import streamlit as st

def render_ops_chat(event, chat_orchestrator):
    """
    Renders an isolated interactive chat component for the selected anomaly event.
    Handles internal state, history management, and LLM orchestration.
    """
    st.markdown("---")
    st.markdown('<div class="section-header">💬 Interactive Ops Copilot</div>', unsafe_allow_html=True)

    # Unique key for context isolation
    context_key = f"chat_{event.store_id}_{event.device_type.value}_{event.start_ts}"

    if "current_chat_id" not in st.session_state or st.session_state.current_chat_id != context_key:
        st.session_state.messages = []
        st.session_state.current_chat_id = context_key

    # Chat window with fixed height
    chat_container = st.container(height=450, border=True)

    with chat_container:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    # Question input field
    if prompt := st.chat_input("שאל אותי על התקלה הזו..."):
        with chat_container:
            with st.chat_message("user"):
                st.markdown(prompt)
        
        st.session_state.messages.append({"role": "user", "content": prompt})

        # Getting response from Groq LLM
        with chat_container:
            with st.chat_message("assistant"):
                with st.spinner("מנתח נתונים..."):
                    anomaly_info = {
                        "device_type": event.device_type.value,
                        "store_id": event.store_id,
                        "anomaly_type": event.anomaly_type,
                        "start_time": str(event.start_ts),
                        "severity": event.severity
                    }
                    
                    response = chat_orchestrator.get_response(
                        anomaly_data=anomaly_info,
                        user_query=prompt,
                        chat_history=st.session_state.messages[:-1]
                    )
                    st.markdown(response)
        
        st.session_state.messages.append({"role": "assistant", "content": response})
        st.rerun()