import streamlit as st
import os
from constants.constants import LEFT_LOGO_PATH, RIGHT_DARK_LOGO_PATH
from utils.front import generate_frontend_backgrounds
import dotenv
dotenv_file = dotenv.find_dotenv()
dotenv.load_dotenv(dotenv_file)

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
    
st.write('Aqui você pode visualizar os status das submissoes ao OJS e também fazer a transferência da submissão para o Dspace.')
st.write('Para começar, faça login.')
st.divider()

st.write('Insira suas credenciais e clique em login para autenticar:')
col4, col5 = st.columns(2)
st.session_state['user_creds'] = st.session_state.get('user_creds',dict())

with col4:
    st.session_state.user_creds['user'] = st.text_input("Usuário", placeholder='user', key='userinput')
with col5:
    st.session_state.user_creds['password'] = st.text_input("Senha", placeholder='password', key='passwordinput')
               
if st.button('Login'):
    if(
        (st.session_state.user_creds.get('user','_') == os.getenv('OJS_user') and 
        st.session_state.user_creds.get('password','_') == os.getenv('OJS_pass')) or
       (st.session_state.user_creds.get('user','_') == os.getenv('SYS_USER') and 
        st.session_state.user_creds.get('password','_') == os.getenv('SYS_PASS'))):
        st.success("Login realizado com sucesso!")
        st.session_state.user_creds['valid'] = True
    else:
        st.error("Credenciais inválidas. Tente novamente.")
        st.session_state.user_creds['valid'] = False
if st.session_state.get('user_creds').get('valid', None) == False and st.button('Esqueci a senha'):
        st.warning("Use as credenciais de acesso do OJS ou entre em contato com o administrador do sistema.")
        
st.write('Versão 0.0.2')

