# import streamlit as st

# from rag import PolicyRAG


# # ----------------------------
# # Page Configuration
# # ----------------------------
# st.set_page_config(
#     page_title="Policy RAG Assistant",
#     page_icon="📄",
#     layout="centered",
# )

# st.title("Employee Policy Assistant")
# st.write(
#     "Ask questions about Expense, Travel, Finance policies or the Employee Handbook."
# )


# # ----------------------------
# # Load RAG
# # ----------------------------
# @st.cache_resource
# def load_rag():
#     return PolicyRAG()


# rag = load_rag()


# # ----------------------------
# # Chat History
# # ----------------------------
# if "messages" not in st.session_state:
#     st.session_state.messages = []


# # Display previous messages
# for message in st.session_state.messages:

#     with st.chat_message(message["role"]):
#         st.markdown(message["content"])

# rag=PolicyRAG()
# # ----------------------------
# # User Input
# # ----------------------------
# question = st.chat_input("Ask your question...")


# if question:

#     # Show user message
#     st.session_state.messages.append(
#         {
#             "role": "user",
#             "content": question,
#         }
#     )

#     with st.chat_message("user"):
#         st.markdown(question)

#     # Generate answer
#     with st.chat_message("assistant"):

#         with st.spinner("Searching documents..."):

#             answer = rag.generate_answer(question)

#             st.markdown(answer)

#     st.session_state.messages.append(
#         {
#             "role": "assistant",
#             "content": answer,
#         }
#     )
import streamlit as st
from rag import PolicyRAG

# ---------------------------------------------------
# Page Configuration
# ---------------------------------------------------
st.set_page_config(
    page_title="Employee AI Assistant",
   
    layout="wide",
)

# ---------------------------------------------------
# Custom CSS
# ---------------------------------------------------
st.markdown("""
<style>

.main {
    padding-top: 1.5rem;
}

.block-container{
    max-width:900px;
}

h1{
    text-align:center;
    color:#0F62FE;
}

.subtitle{
    text-align:center;
    color:gray;
    font-size:17px;
    margin-bottom:25px;
}

.stChatMessage{
    border-radius:12px;
    padding:12px;
}

</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------
# Header
# ---------------------------------------------------
st.markdown(
    "<h1>Employee AI ssistant</h1>",
    unsafe_allow_html=True,
)

st.markdown(
    """
<div class="subtitle">
Ask questions related to the Expense Policy, Travel Policy,
Finance Policy, or Employee Handbook.
</div>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------
# Sidebar
# ---------------------------------------------------
with st.sidebar:

    st.title("Available Documents")

    st.success("Expense Policy")

    st.success("Travel Policy")

    st.success("Finance Policy")

    st.success("Employee Handbook")

    st.divider()

    st.info(
        """
The assistant answers questions only from the uploaded company policies.

If the answer is unavailable, it will clearly say so instead of making up information.
"""
    )

# ---------------------------------------------------
# Load RAG
# ---------------------------------------------------
@st.cache_resource
def load_rag():
    return PolicyRAG()


rag = load_rag()

# ---------------------------------------------------
# Chat History
# ---------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ---------------------------------------------------
# User Input
# ---------------------------------------------------
question = st.chat_input("Ask a policy question...")

if question:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": question,
        }
    )

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner("Searching company policies..."):

            answer = rag.generate_answer(question)

            st.markdown(answer)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer,
        }
    )