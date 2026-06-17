import streamlit as st
import requests
import os

st.set_page_config(
    page_title="电商客服RAG问答系统",
    page_icon="🛒",
    layout="wide"
)

st.title("🛒 电商客服RAG问答系统")

API_URL = st.sidebar.text_input(
    "API地址",
    value=os.getenv("API_URL", "http://localhost:8000")
)

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "citations" in message:
            with st.expander("查看引用来源"):
                for i, citation in enumerate(message["citations"], 1):
                    st.markdown(f"**来源 {i}:** {citation['source']}")
                    st.markdown(f"**相似度:** {citation['score']:.4f}")
                    st.markdown(f"**片段:** {citation['snippet']}")
                    st.markdown("---")

if prompt := st.chat_input("请输入您的问题..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    with st.chat_message("user"):
        st.markdown(prompt)
    
    with st.chat_message("assistant"):
        with st.spinner("正在思考..."):
            try:
                response = requests.post(
                    f"{API_URL}/query",
                    json={"question": prompt, "top_k": 3}
                )
                response.raise_for_status()
                data = response.json()
                
                answer = data["answer"]
                citations = data.get("citations", [])
                
                st.markdown(answer)
                
                if citations:
                    with st.expander("查看引用来源"):
                        for i, citation in enumerate(citations, 1):
                            st.markdown(f"**来源 {i}:** {citation['source']}")
                            st.markdown(f"**相似度:** {citation['score']:.4f}")
                            st.markdown(f"**片段:** {citation['snippet']}")
                            st.markdown("---")
                
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "citations": citations
                })
            except Exception as e:
                st.error(f"请求失败: {str(e)}")
