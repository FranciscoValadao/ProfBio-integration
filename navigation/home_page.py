import streamlit as st
from constants.constants import LEFT_LOGO_PATH, RIGHT_DARK_LOGO_PATH
from utils.front import generate_frontend_backgrounds



st.set_page_config(page_title='Home Page', page_icon=':herb:')

page_img_background =  generate_frontend_backgrounds()
st.markdown(page_img_background, unsafe_allow_html=True)
col1, col2, col3 = st.columns(3)
with col1:
    st.image(LEFT_LOGO_PATH, width=100)
with col2:
    st.header('Bem Vind@!')
    st.write('Este é o sistema de integração entre o OJS e Dspace do Profbio')
with col3:
    st.image(RIGHT_DARK_LOGO_PATH)
st.write('Aqui você pode visualizar os status das submissoes ao OJS e também fazer a transferência da submissão para o Dspace')
st.write('Para começar, acesse o menu ao lado')
st.write('Versâo 0.0.1')

