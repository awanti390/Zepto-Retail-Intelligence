import streamlit as st

from chatbot.sql_agent import ask_ai


def render_chatbot():

    st.divider()

    st.subheader("🤖 Zepto AI Assistant")

    st.caption(
        "Ask questions about sales, customers, "
        "profitability, stores and operations."
    )

    if "zepto_messages" not in st.session_state:
        st.session_state.zepto_messages = []

    if st.button(
        "Clear Conversation",
        key="clear_zepto_chat"
    ):
        st.session_state.zepto_messages = []
        st.rerun()

    with st.container(height=450):

        for message in st.session_state.zepto_messages:

            with st.chat_message(message["role"]):

                st.markdown(message["content"])

                if message.get("sql"):

                    with st.expander("View Generated SQL"):

                        st.code(
                            message["sql"],
                            language="sql"
                        )

                if message.get("data") is not None:

                    with st.expander("View Query Results"):

                        st.dataframe(
                            message["data"],
                            use_container_width=True,
                            hide_index=True
                        )

    question = st.chat_input(
        "Ask a business question...",
        key="zepto_chat_input"
    )

    if question:

        history = "\n".join(
            f"{message['role']}: {message['content']}"
            for message in
            st.session_state.zepto_messages[-6:]
        )

        st.session_state.zepto_messages.append({
            "role": "user",
            "content": question
        })

        try:

            with st.spinner(
                "Analysing your business data..."
            ):

                result = ask_ai(
                    question,
                    history
                )

            st.session_state.zepto_messages.append({
                "role": "assistant",
                "content": result["answer"],
                "sql": result["sql"],
                "data": result["data"]
            })

        except Exception:

            st.session_state.zepto_messages.append({
                "role": "assistant",
                "content": (
                    "Unable to complete the analysis. "
                    "Please try another question or "
                    "check the API and database connection."
                )
            })

        st.rerun()