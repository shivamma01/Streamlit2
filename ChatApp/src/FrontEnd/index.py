import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen

import streamlit as st

API = "http://127.0.0.1:8000/chat"


st.title("Chat App")

if "messages" not in st.session_state:
    st.session_state.messages = []
if "is_generating" not in st.session_state:
    st.session_state.is_generating = False
if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None
if "error" not in st.session_state:
    st.session_state.error = None

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if st.session_state.error:
    st.error(st.session_state.error)

if prompt := st.chat_input(
    "Type your message...",
    disabled=st.session_state.is_generating,
):
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.session_state.pending_prompt = prompt
    st.session_state.is_generating = True
    st.session_state.error = None
    st.rerun()

if st.session_state.is_generating:
    try:
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                with urlopen(
                    f"{API}?{urlencode({'msg': st.session_state.pending_prompt})}",
                    timeout=120,
                ) as response:
                    data = json.loads(response.read().decode("utf-8"))
                if not isinstance(data, dict) or not isinstance(
                    data.get("response"), str
                ):
                    raise ValueError("The backend did not return a response string.")
        st.session_state.messages.append(
            {"role": "assistant", "content": data["response"]}
        )
    except HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        st.session_state.error = (
            f"Backend API returned HTTP {error.code}: {detail or error.reason}"
        )
    except (URLError, TimeoutError) as error:
        st.session_state.error = f"Could not connect to the backend API at {API}: {error}"
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as error:
        st.session_state.error = f"Invalid response from the backend API: {error}"
    finally:
        st.session_state.is_generating = False
        st.session_state.pending_prompt = None
    st.rerun()