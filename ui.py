import os
import glob
import uuid

import streamlit as st

from langchain.messages import HumanMessage, ToolMessage

from weather_agent import weather_agent

st.set_page_config(page_title='Weather & Storm Agent', page_icon='⛈️')
st.title('⛈️ Weather & Storm Prediction Agent')
st.caption('Live weather, rain and storm predictions for any city, with downloadable PDF reports.')

# --- Session memory (Streamlit re-runs this file on every click) ---
if 'messages' not in st.session_state:
    st.session_state.messages= []  # chat history to display

if 'thread_id' not in st.session_state:
    st.session_state.thread_id= str(uuid.uuid4())  # agent memory id (one per browser session)

if 'reports' not in st.session_state:
    st.session_state.reports=[]

        
def find_pdf(messages):
    '''Look through THIS turn's messages for the PDF tool's result.'''
    last_human= max(i for i, m in enumerate(messages) if isinstance(m, HumanMessage))

    for m in reversed(messages[last_human:]):
        if isinstance (m, ToolMessage) and m.name == 'save_analysis_pdf':
                path= str(m.content).strip()
                if path.endswith('.pdf') and os.path.exists(path):
                    return path

    return None



def pdf_button(path, key):
     with open(path, 'rb') as f:
          st.download_button('📄 Download PDF report', f.read(),
                             file_name= os.path.basename(path),
                             mime= 'application/pdf', key=key)


# ---- Show Chat History ----
for i, msg in enumerate(st.session_state.messages):
    with st.chat_message(msg['role']):
         st.markdown(msg['content'])
         if msg.get('pdf') and os.path.exists(msg['pdf']):
              pdf_button(msg['pdf'], key= f'dl_{i}')

# ---- New Question ----
if user_question := st.chat_input('Ask about weather, rain or storms in any city...'):
    st.session_state.messages.append({'role': 'user', 'content': user_question})
    with st.chat_message('user'):
        st.markdown(user_question)

    with st.chat_message('assistant'):
        pdf_path= None
        try:
            with st.spinner('Agent is planning and checking live weather ...'):
                 response= weather_agent.invoke(
                      {'messages': [HumanMessage(content= user_question)]},
                      config={'configurable': {'thread_id': st.session_state.thread_id}},
                 )
            answer= response['messages'][-1].text
            pdf_path= find_pdf(response['messages'])
            if pdf_path:
                st.session_state.reports.append(pdf_path)

        except Exception as e:
            err= f'{type(e).__name} {e}'
            if 'RateLimit' in err or "429" in err or 'RESOURCE_EXHAUSTED' in err:
                answer= ('⏳ The AI service is busy (rate limit reached). '
                          'Please wait about a minute and ask again.')
            else:
                answer = f'⚠️ The assistant is temporarily unavailable ({type(e).__name__}). Please try again.'

        st.markdown(answer)
        if pdf_path:
            pdf_button(pdf_path, key=f'dl_{len(st.session_state.messages)}')

    st.session_state.messages.append(
         {'role': 'assistant', 'content': answer, 'pdf': pdf_path}
    )


# ---- Sidebar: all saved reports (kept at the bottom so it includes the newest) ---
with st.sidebar:
    if st.button('🗑️ New Chat'):
        st.session_state.messages=[]
        st.session_state.thread_id= str(uuid.uuid4())
        st.rerun()

    st.header ('📚 Your reports')

    if not st.session_state.reports:
        st.write('No Reports yet.')

    for p in reversed(st.session_state.reports):
        if os.path.exists(p):
            with open (p, 'rb') as fh:
                st.download_button(os.path.basename(p), fh.read(),
                file_name= os.path.basename(p),
                mime = 'application/pdf', key= f'side_{p}'
            )

    
     
    