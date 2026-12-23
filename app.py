import streamlit as st
import requests
import uuid

st.set_page_config(page_title="Customer Support")
st.title("Customer Support")

if "last_payload" not in st.session_state:
    st.session_state.last_payload = None

if "reply" not in st.session_state:
    st.session_state.reply = ""


def reset_customer():
    st.session_state.last_payload = None
    st.session_state.reply = ""


customer = st.selectbox(
    "Customer",
    ["A", "B"],
    format_func=lambda c: "Fatima (A)" if c == "A" else "Ahmed (B)",
    on_change=reset_customer
)

test_mode = st.checkbox("Test URL", value=True)

if test_mode:
    url = "http://127.0.0.1:5678/webhook-test/customer"
else:
    url = "http://127.0.0.1:5678/webhook/customer"

message = st.text_area("Message", max_chars=500)


def send_request(payload):
    try:
        response = requests.post(
            url,
            json=payload,
            timeout=120
        )

        data = response.json()

        st.session_state.reply = data.get(
            "reply",
            "No reply received."
        )

    except (requests.RequestException, ValueError):
        st.session_state.reply = (
            "Communication error. Please retry."
        )


col1, col2 = st.columns(2)

if col1.button("Send"):
    if message.strip():
        payload = {
            "customer": customer,
            "event": str(uuid.uuid4()),
            "message": message
        }

        st.session_state.last_payload = payload
        send_request(payload)
    else:
        st.warning("Please enter a message.")

if col2.button(
    "Replay same event",
    disabled=st.session_state.last_payload is None
):
    send_request(st.session_state.last_payload)

if st.session_state.last_payload:
    st.caption(
        "Event ID: " + st.session_state.last_payload["event"]
    )

if st.session_state.reply:
    st.subheader("Response")
    st.write(st.session_state.reply)