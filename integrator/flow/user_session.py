import streamlit as st

def check_user():
    if not st.session_state.get('user_creds', None):
        st.warning("Você precisa estar logado para acessar este recurso.")
        st.stop()
    elif not st.session_state.user_creds.get('valid', False):
        st.warning("Faça login em Home Page para acessar as funcionalidades.")
        st.stop()
    else:
        pass