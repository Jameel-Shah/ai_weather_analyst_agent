import os
import uuid

import streamlit as st
from langchain.messages import HumanMessage, ToolMessage

from weather_agent import weather_agent

st.set_page_config(page_title='Weather & Storm Agent', page_icon='⛈️')
st.title('⛈️ Weather & Storm Prediction Agent')
st.caption('Live weather, rain and storm predictions for any city, with downloadable PDF reports.')


# ---------- Chat storage ----------
def new_chat():
    chat_id = str(uuid.uuid4())
    st.session_state.chats[chat_id] = {'title': 'New chat', 'messages': [], 'reports': []}
    st.session_state.current = chat_id


if 'chats' not in st.session_state:
    st.session_state.chats = {}
    new_chat()

chat_id = st.session_state.current          # id of the chat on screen (also the agent thread_id)
chat = st.session_state.chats[chat_id]      # that chat's data


# ---------- Helpers ----------
def find_pdf(messages):
    """Look through THIS turn's messages for the PDF tool's result."""
    last_human = max(i for i, m in enumerate(messages) if isinstance(m, HumanMessage))
    for m in reversed(messages[last_human:]):
        if isinstance(m, ToolMessage) and m.name == 'save_analysis_pdf':
            path = str(m.content).strip()
            if path.endswith('.pdf') and os.path.exists(path):
                return path
    return None


def pdf_button(path, key, label='📄 Download PDF report'):
    with open(path, 'rb') as f:
        st.download_button(label, f.read(),
                           file_name=os.path.basename(path),
                           mime='application/pdf', key=key)


# ---------- Show the current chat ----------
for i, msg in enumerate(chat['messages']):
    with st.chat_message(msg['role']):
        st.markdown(msg['content'])
        if msg.get('pdf') and os.path.exists(msg['pdf']):
            pdf_button(msg['pdf'], key=f'dl_{chat_id}_{i}')


# ---------- New question ----------
if user_question := st.chat_input('Ask about weather, rain or storms in any city...'):
    chat['messages'].append({'role': 'user', 'content': user_question})
    if chat['title'] == 'New chat':
        chat['title'] = user_question[:30]          # first question becomes the title

    with st.chat_message('user'):
        st.markdown(user_question)

    with st.chat_message('assistant'):
        pdf_path = None
        try:
            with st.spinner('Agent is planning and checking live weather ...'):
                response = weather_agent.invoke(
                    {'messages': [HumanMessage(content=user_question)]},
                    config={'configurable': {'thread_id': chat_id}},
                )
            answer = response['messages'][-1].text
            pdf_path = find_pdf(response['messages'])
            if pdf_path:
                chat['reports'].append(pdf_path)

        except Exception as e:
            err = f'{type(e).__name__} {e}'
            if 'RateLimit' in err or '429' in err or 'RESOURCE_EXHAUSTED' in err:
                answer = ('⏳ The AI service is busy (rate limit reached). '
                          'Please wait about a minute and ask again.')
            else:
                answer = f'⚠️ The assistant is temporarily unavailable ({type(e).__name__}). Please try again.'

        st.markdown(answer)
        if pdf_path:
            pdf_button(pdf_path, key=f'dl_{chat_id}_{len(chat["messages"])}')

    chat['messages'].append({'role': 'assistant', 'content': answer, 'pdf': pdf_path})


# ---------- Sidebar (at the bottom so it shows the newest title and reports) ----------
with st.sidebar:
    if st.button('➕ New chat'):
        if chat['messages']:          # don't pile up empty chats
            new_chat()
        st.rerun()

    st.subheader('💬 Chats')
    for cid, c in reversed(list(st.session_state.chats.items())):   # newest first
        label = ('🟢 ' if cid == chat_id else '') + c['title']
        if st.button(label, key=f'chat_{cid}'):
            st.session_state.current = cid
            st.rerun()

    st.subheader('📚 Reports in this chat')
    if not chat['reports']:
        st.write('No reports yet.')
    for p in reversed(chat['reports']):
        if os.path.exists(p):
            pdf_button(p, key=f'side_{chat_id}_{p}', label=os.path.basename(p))