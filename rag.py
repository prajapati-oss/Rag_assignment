# from langchain_chroma import Chroma
# from langchain_huggingface import HuggingFaceEmbeddings
# from langchain_groq import ChatGroq
# from langchain.prompts import ChatPromptTemplate
# from rank_bm25 import BM25Okapi
# import pickle
# from config import (
#     CHROMA_DB,
#     EMBEDDING_MODEL,
#     MODEL_NAME,
#     GROQ_API_KEY,
#     TOP_K,
#     SYSTEM_PROMPT,
# )


# class PolicyRAG:

#     def __init__(self):

#         embeddings = HuggingFaceEmbeddings(
#             model_name=EMBEDDING_MODEL
#         )

#         self.vector_db = Chroma(
#             persist_directory=CHROMA_DB,
#             embedding_function=embeddings,
#         )

#         self.retriever = self.vector_db.as_retriever(
#             search_kwargs={"k": TOP_K}
#         )

#         self.llm = ChatGroq(
#             api_key=GROQ_API_KEY,
#             model=MODEL_NAME,
#             temperature=0,
#         )

#         self.prompt = ChatPromptTemplate.from_template(
#             """
# {system_prompt}

# Context:
# {context}

# Question:
# {question}

# Answer:
# """
#         )

#         with open("chunks.pkl", "rb") as f:
#            self.documents = pickle.load(f)

#         tokenized_docs = [
#         doc.page_content.lower().split()
#         for doc in self.documents]

#         self.bm25 = BM25Okapi(tokenized_docs)
#     def bm25_search(self, query, k=3):
#         tokens = query.lower().split()

#         scores = self.bm25.get_scores(tokens)

#         ranked = sorted(
#         zip(scores, self.documents),
#         reverse=True,
#         key=lambda x: x[0]
#     )

#         return [doc for _, doc in ranked[:k]]

#     def hybrid_search(self, question):
#         vector_docs = self.retriever.invoke(question)

#         bm25_docs = self.bm25_search(question)

#         combined = []
    
#         seen = set()
    
#         for doc in vector_docs + bm25_docs:
    
#             if doc.page_content not in seen:
#                 combined.append(doc)
#                 seen.add(doc.page_content)
    
#         return combined

    

#     def build_context(self, documents):

#         context = []

#         for doc in documents:
#             document = doc.metadata.get("document", "Unknown")
#             page = doc.metadata.get("page", "Unknown")

#             context.append(
#                 f"""
# Document: {document}


# Content:
# {doc.page_content}
# """
#             )

#         return "\n\n".join(context)

#     def generate_answer(self, question):

#         documents = self.hybrid_search(question)
#         #documents = self.retriever.invoke(question)

#         print("=" * 60)
#         print("Question:", question)
#         print("Retrieved Documents:", len(documents))
         
#         for i, doc in enumerate(documents):
#             print(f"\nDocument {i+1}")
#             print("Metadata:", doc.metadata)
#             print("Content:")
#             print(doc.page_content)
#         print("=" * 60)

#         if not documents:
#             return "I couldn't find sufficient information in the provided documents."

#         context = self.build_context(documents)

#         chain = self.prompt | self.llm

#         response = chain.invoke(
#             {
#                 "system_prompt": SYSTEM_PROMPT,
#                 "context": context,
#                 "question": question,
#             }
#         )

#         return response.content

import os
import re
import pickle

from rank_bm25 import BM25Okapi

from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

from config import (
    CHROMA_DB,
    EMBEDDING_MODEL,
    MODEL_NAME,
    GROQ_API_KEY,
    TOP_K,
    SYSTEM_PROMPT,
)


class PolicyRAG:

    def __init__(self):

        # Embedding Model
        embeddings = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL
        )

        # Vector Database
        self.vector_db = Chroma(
            persist_directory=CHROMA_DB,
            embedding_function=embeddings,
        )

        # Retriever (MMR gives better diversity)
        self.retriever = self.vector_db.as_retriever(
            search_type="mmr",
            search_kwargs={
                "k": TOP_K,
                "fetch_k": 10,
                "lambda_mult": 0.5,
            },
        )

        # LLM
        self.llm = ChatGroq(
            api_key=GROQ_API_KEY,
            model=MODEL_NAME,
            temperature=0,
        )

        # Prompt
        self.prompt = ChatPromptTemplate.from_template(
            """
{system_prompt}

Context:
{context}

Question:
{question}

Answer:
"""
        )

        # Load chunks for BM25
        chunk_file = os.path.join(CHROMA_DB, "chunks.pkl")

        with open(chunk_file, "rb") as f:
            self.documents = pickle.load(f)

        tokenized_docs = [
            re.findall(r"\w+", doc.page_content.lower())
            for doc in self.documents
        ]

        self.bm25 = BM25Okapi(tokenized_docs)

    # ---------------------------------------------------------

    def bm25_search(self, query, k=TOP_K):

        tokens = re.findall(r"\w+", query.lower())

        scores = self.bm25.get_scores(tokens)

        ranked = sorted(
            zip(scores, self.documents),
            key=lambda x: x[0],
            reverse=True,
        )

        return [doc for _, doc in ranked[:k]]

    # ---------------------------------------------------------

    def hybrid_search(self, question):

        vector_docs = self.retriever.invoke(question)

        bm25_docs = self.bm25_search(question)

        combined = []
        seen = set()

        # Vector results first
        for doc in vector_docs:

            if doc.page_content not in seen:
                combined.append(doc)
                seen.add(doc.page_content)

        # Add BM25 results
        for doc in bm25_docs:

            if doc.page_content not in seen:
                combined.append(doc)
                seen.add(doc.page_content)

        return combined

    # ---------------------------------------------------------

    def build_context(self, documents):

        context = []

        for doc in documents:

            source = doc.metadata.get("document", "Unknown")

            context.append(
                f"""
Source: {source}

{doc.page_content}
"""
            )

        return "\n\n".join(context)

    # ---------------------------------------------------------

    def generate_answer(self, question):

    # Retrieve documents
        documents = self.hybrid_search(question)
    
        if not documents:
            return "I couldn't find sufficient information in the provided documents."
    
        # Build context
        context = self.build_context(documents)
    
        if not context.strip():
            return "I couldn't find sufficient information in the provided documents."
    
        # Generate answer
        chain = self.prompt | self.llm
    
        response = chain.invoke(
            {
                "system_prompt": SYSTEM_PROMPT,
                "context": context,
                "question": question,
            }
        )
    
        answer = response.content.strip()
    
        # Format the answer
        format_prompt = f"""
Rewrite the following answer.

Rules:
1. Do not change any facts.
2. Do not add or remove information.
3. Do not change numbers, dates, or currency values.
4. Use proper Markdown formatting.
5. Put each point on a separate line using '-'.
6. Keep a short introduction if present.
7. Keep the source on a new line at the end.
8. Return only the formatted answer.

Answer:

{answer}
"""

        formatted = self.llm.invoke(format_prompt)

        answer = formatted.content.strip()
    
        # Safety formatting
        answer = answer.replace("• ", "\n- ")
        answer = answer.replace("Source:", "\n\n**Source:**")
    
        return answer