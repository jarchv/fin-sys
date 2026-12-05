import streamlit as st
from src.agents.investment_agent import ask_investment_agent

from src.market_data.sync import sync_market_data

report = sync_market_data()
print("\nDetailed report:")

for item in report:
    print(item)

st.set_page_config(
    page_title="Investment Agent",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Investment Agent")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Mostrar historial
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Entrada del usuario
if prompt := st.chat_input("Pregunta sobre tus inversiones..."):

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Analizando tus inversiones..."):
            response = ask_investment_agent(prompt)
            st.markdown(response)

    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })
