import streamlit as st
from backend.analysis import llm
from langchain.chains import create_history_aware_retriever, create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory


def render_chat_interface():

    st.markdown("""
        <style>
        .chat-header {
            background: linear-gradient(135deg, #1e293b, #0f172a);
            border-radius: 12px;
            padding: 0.9rem 1.2rem;
            margin-bottom: 1rem;
        }
        .chat-header h3 { margin:0; font-size:1.05rem; color:#e2e8f0; }
        .chat-header p  { margin:0.2rem 0 0; font-size:0.78rem; color:#64748b; }
        .stChatInput {
            position: fixed;
            bottom: 0;
            padding: 1rem;
            background-color: white;
            z-index: 1000;
            border-top: 1px solid #e2e8f0;
        }
        .stChatFloatingInputContainer { margin-bottom: 20px; }
        </style>
    """, unsafe_allow_html=True)

    st.markdown("""
        <div class="chat-header">
            <h3>💬 Chat with the Resume</h3>
            <p>Ask anything about the candidate's background, skills, or experience</p>
        </div>
    """, unsafe_allow_html=True)

    # Session state initialisation
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "store" not in st.session_state:
        st.session_state.store = {}

    if "vector_store" not in st.session_state:
        st.info("📂 Upload a resume and run the analysis first to enable chat.")
        st.markdown("""
            **Once analyzed you can ask:**
            - 🎓 Education and qualifications
            - 💼 Work history and responsibilities
            - 🛠️ Technical skills and tools
            - 🏆 Achievements and notable projects
        """)
        return

    # ── RAG chain setup ───────────────────────────────────────
    retriever = st.session_state.vector_store.as_retriever(
        search_type="mmr",
        search_kwargs={"k": 4, "fetch_k": 10},
    )

    contextualize_q_prompt = ChatPromptTemplate.from_messages([
        ("system",
         "Given the chat history and the latest user question, which may reference "
         "earlier context, reformulate it as a standalone question that can be understood "
         "without the chat history. Do NOT answer it — only reformulate if needed."),
        MessagesPlaceholder("chat_history"),
        ("human", "{input}"),
    ])

    history_aware_retriever = create_history_aware_retriever(
        llm, retriever, contextualize_q_prompt
    )

    qa_prompt = ChatPromptTemplate.from_messages([
        ("system",
         "You are a helpful assistant answering questions about a candidate's resume. "
         "Use only the retrieved resume context to answer. Be specific and cite details "
         "from the resume where possible. If the information isn't in the resume, say so "
         "clearly. Keep answers concise — 2 to 4 sentences unless more detail is needed.\n\n"
         "{context}"),
        MessagesPlaceholder("chat_history"),
        ("human", "{input}"),
    ])

    question_answer_chain = create_stuff_documents_chain(llm, qa_prompt)
    retrieval_chain = create_retrieval_chain(history_aware_retriever, question_answer_chain)

    def get_session_history(session_id: str) -> BaseChatMessageHistory:
        if session_id not in st.session_state.store:
            st.session_state.store[session_id] = ChatMessageHistory()
        return st.session_state.store[session_id]

    conversational_chain = RunnableWithMessageHistory(
        retrieval_chain,
        get_session_history,
        input_messages_key="input",
        history_messages_key="chat_history",
        output_messages_key="answer",
    )

    # ── Starter question buttons (shown only before first message) ──
    if not st.session_state.messages:
        st.markdown("**💡 Try asking:**")
        starters = [
            "What are the candidate's top technical skills?",
            "How many years of experience do they have?",
            "What is their highest qualification?",
            "Have they worked in a similar role before?",
        ]
        cols = st.columns(2)
        for i, q in enumerate(starters):
            if cols[i % 2].button(q, key=f"sq_{i}", use_container_width=True):
                st.session_state["_inject_prompt"] = q
                st.rerun()

    # ── Chat display ──────────────────────────────────────────
    chat_container = st.container()
    st.markdown("<div style='height:90px;'></div>", unsafe_allow_html=True)

    user_input = st.chat_input("Ask about the resume...")

    # Inject a starter question if one was clicked
    if "_inject_prompt" in st.session_state:
        user_input = st.session_state.pop("_inject_prompt")

    with chat_container:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})

        with chat_container:
            with st.chat_message("user"):
                st.markdown(user_input)

            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    response = conversational_chain.invoke(
                        {"input": user_input, "chat_history": st.session_state.messages},
                        config={"configurable": {"session_id": "resume_session"}},
                    )
                answer = response["answer"]
                st.markdown(answer)

        st.session_state.messages.append({"role": "assistant", "content": answer})
        st.rerun()

    # Clear chat
    if st.session_state.messages:
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.session_state.store = {}
            st.rerun()