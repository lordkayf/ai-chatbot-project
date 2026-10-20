
import streamlit as st
from groq import Groq
from tavily import TavilyClient

from utils.documents import extract_text, split_text
from utils.retrieval import build_index, retrieve_chunks


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------
st.set_page_config(
    page_title="AI Chatbot",
    page_icon="🤖",
)

st.title("🤖 My AI Chatbot")
st.caption("NeoStats assessment practice")


# --------------------------------------------------
# 2. SIDEBAR SETTINGS
# --------------------------------------------------

st.sidebar.header("Search Settings")

answer_mode = st.sidebar.selectbox(
    "Choose answer source",
    [
        "Document only",
        "Live web search",
        "Both document and web",
    ],
)

response_style = st.sidebar.radio(
    "Response length",
    ["Concise", "Detailed"],
    index=0,
    help="Choose whether answers should be short or in-depth.",
)


st.sidebar.header("Document Knowledge Base")

uploaded_file = st.sidebar.file_uploader(
    "Upload a PDF or TXT",
    type=["pdf", "txt"],
)


# --------------------------------------------------
# 3. PROCESS UPLOADED DOCUMENT
# --------------------------------------------------
if uploaded_file:
    file_signature = (
        uploaded_file.name,
        uploaded_file.size,
    )

    if st.session_state.get("file_signature") != file_signature:
        try:
            with st.spinner("Processing document..."):
                document_text = extract_text(uploaded_file)
                chunks = split_text(document_text)
                embeddings = build_index(chunks)

                st.session_state["document_chunks"] = chunks
                st.session_state["document_embeddings"] = embeddings
                st.session_state["file_signature"] = file_signature

            st.sidebar.success(
                f"Indexed {len(chunks)} text chunks."
            )

        except Exception as exc:
            st.sidebar.error(
                f"Document processing failed: {exc}"
            )


# --------------------------------------------------
# 4. LOAD API KEYS AND CREATE GROQ CLIENT
# --------------------------------------------------
try:
    groq_api_key = st.secrets["GROQ_API_KEY"]
except (KeyError, FileNotFoundError):
    st.error(
        "Groq API key not found. Check "
        ".streamlit/secrets.toml."
    )
    st.stop()

client = Groq(api_key=groq_api_key)


# --------------------------------------------------
# 5. INITIALIZE CHAT HISTORY
# --------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []


# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        # Display saved source links with their answers
        if message["role"] == "assistant":
            for source in message.get("sources", []):
                st.markdown(
                    f"- [{source['title']}]({source['url']})"
                )


# --------------------------------------------------
# 6. ACCEPT A NEW QUESTION
# --------------------------------------------------
prompt = st.chat_input("Ask me anything...")


if prompt:

    # Save and display user question
    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    # --------------------------------------------------
    # 7. RETRIEVE RELEVANT DOCUMENT CONTEXT
    # --------------------------------------------------
    context = ""
    document_results = []

    if (
        answer_mode in ["Document only", "Both document and web"]
        and "document_chunks" in st.session_state
    ):
        document_results = retrieve_chunks(
            prompt,
            st.session_state["document_chunks"],
            st.session_state["document_embeddings"],
            top_k=3,
            min_score=0.35,
        )

        if document_results:
            context = "\n\n".join(
                item["text"] for item in document_results
            )

    if not context:
        context = "NO_RELEVANT_DOCUMENT_CONTEXT"

    # --------------------------------------------------
    # 8. LIVE WEB SEARCH
    # --------------------------------------------------
    web_context = ""
    web_sources = []
    web_search_error = None

    if answer_mode in [
        "Live web search",
        "Both document and web",
    ]:
        try:
            tavily_api_key = st.secrets.get(
                "TAVILY_API_KEY", ""
            )

            if not tavily_api_key:
                raise ValueError(
                    "TAVILY_API_KEY is missing from "
                    ".streamlit/secrets.toml."
                )

            tavily_client = TavilyClient(
                api_key=tavily_api_key
            )

            with st.spinner("Searching the web..."):
                search_response = tavily_client.search(
                    query=prompt.strip(),
                    max_results=5,
                    search_depth="basic",
                )

            web_sources = search_response.get("results", [])

            web_context = "\n\n".join(
                (
                    f"Title: {item.get('title', 'Untitled')}\n"
                    f"URL: {item.get('url', '')}\n"
                    f"Content: {item.get('content', '')}"
                )
                for item in web_sources
            )

            if not web_sources:
                st.warning("Web search returned no results.")

        except Exception as exc:
            web_search_error = str(exc)
            st.error(
                f"Web search failed ({type(exc).__name__}): {exc}"
            )

    # Do not pretend web search succeeded when it failed
    if (
        answer_mode == "Live web search"
        and (web_search_error or not web_sources)
    ):
        st.error(
            "No web-based answer was generated because "
            "the search did not return usable results."
        )
        st.stop()

    # --------------------------------------------------
 
    # --------------------------------------------------
    # 9. PREPARE THE SYSTEM MESSAGE
    # --------------------------------------------------

    # Choose answer-source instructions
    if answer_mode == "Document only":
        source_instructions = (
            "Answer questions using only relevant uploaded-document "
            "context. If no relevant context is available, say that "
            "the information was not found in the document. "
            "Do not use general knowledge as a substitute."
        )
        combined_context = f"DOCUMENT CONTEXT:\n{context}"

    elif answer_mode == "Live web search":
        source_instructions = (
            "Answer using the supplied live web search results. "
            "Do not invent facts, citations, or URLs. If the results "
            "do not support an answer, say so."
        )
        combined_context = f"WEB SEARCH RESULTS:\n{web_context}"

    else:
        source_instructions = (
            "Use the uploaded document and live web search results. "
            "Clearly distinguish document information from web "
            "information. Do not invent facts or claim a source "
            "supports something it does not."
        )
        combined_context = (
            f"DOCUMENT CONTEXT:\n{context}\n\n"
            f"WEB SEARCH RESULTS:\n"
            f"{web_context or 'No relevant web results found.'}"
        )

    # Choose response length
    if response_style == "Concise":
        length_instructions = (
            "Keep answers short and direct, ideally 2–5 sentences. "
            "Use brief bullet points when helpful. Include the "
            "most important information without unnecessary detail."
        )
    else:
        length_instructions = (
            "Provide a detailed, well-organized answer. Explain "
            "important concepts step by step, include examples "
            "where useful, and use headings and bullet points "
            "when appropriate. Avoid unnecessary repetition."
        )

    # Build the final system message
    system_message = {
        "role": "system",
        "content": (
            "You are a helpful research assistant. "
            f"{source_instructions}\n\n"
            f"Response style: {length_instructions}\n\n"
            f"{combined_context}"
        ),
    }

    # --------------------------------------------------
    # 10. GENERATE THE ANSWER WITH GROQ
    # --------------------------------------------------
    with st.chat_message("assistant"):
        with st.spinner("Generating answer..."):
            try:
                response = client.chat.completions.create(
                    model="openai/gpt-oss-20b",
                    messages=[
                        system_message,
                        *st.session_state.messages,
                    ],
                    temperature=0.3,
                    max_tokens=1024,
                )

                answer = (
                    response.choices[0].message.content
                    or "The model returned an empty response."
                )

                st.markdown(answer)

                # Save valid clickable web sources with the answer
                saved_sources = []

                if answer_mode in [
                    "Live web search",
                    "Both document and web",
                ]:
                    for item in web_sources:
                        url = item.get("url", "")

                        if url.startswith(("https://", "http://")):
                            saved_sources.append({
                                "title": item.get("title", "Web result"),
                                "url": url,
                            })

                if saved_sources:
                    st.markdown("### Web sources")

                    for source in saved_sources:
                        st.markdown(
                            f"- [{source['title']}]({source['url']})"
                        )

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                })

            except Exception as exc:
                st.error(f"AI request failed: {exc}")
