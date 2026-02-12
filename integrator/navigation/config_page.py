import streamlit as st
import dotenv
import os
from constants.constants import LOGS_PATH
from classes.routines import routine_scheduler
from utils.front import generate_frontend_backgrounds
import utils.tools as tools
from flow.user_session import check_user

dotenv_file = dotenv.find_dotenv()
dotenv.load_dotenv(dotenv_file)


st.set_page_config(page_title='Configurações', page_icon=':gear:')
page_img_background =  generate_frontend_backgrounds()
st.markdown(page_img_background, unsafe_allow_html=True)

st.header('Configurações e Acesso')
creds = {}
st.write('Aqui você pode configurar o acesso ao Streamlit Debugger e outras configurações.')

check_user()

tab1, tab2, tab3, tab4 = st.tabs(["Credenciais", "Logs", "Agendador", "Acessos"])

with tab1:
     col1, col2 = st.columns(2)
     with col1:
          st.write("Credenciais do OJS")
          on = st.toggle("Editar credenciais privadas", key='ojs_creds')
          if st.session_state.ojs_creds:
               creds['ojs_url'] = st.text_input("URL do OJS", placeholder=os.getenv('OJS'), key='ojs_url')
               creds['ojs_user'] = st.text_input("Usuário", placeholder=os.getenv('OJS_user'), key='ojs_user')
               creds['ojs_pass'] = st.text_input("Senha", placeholder=os.getenv('OJS_pass'), key='ojs_pass')
               creds['ojs_key'] = st.text_input("Chave de Acesso", placeholder=os.getenv('OJS_key'), key='ojs_key')
     with col2:
          st.write("Credenciais do Dspace")
          st.toggle("Editar credenciais privadas", key='dspace_creds')
          if st.session_state.dspace_creds:
               creds['dspace_url'] = st.text_input("URL do Dspace", placeholder=os.getenv('DSPACE'), key='dspace_url')
               creds['dspace_user'] = st.text_input("Usuário", placeholder=os.getenv('DSPACE_user'), key='dspace_user')
               creds['dspace_pass'] = st.text_input("Senha", placeholder=os.getenv('DSPACE_pass'), key='dspace_pass')

     if st.button('Salvar novas credenciais'):
          if creds.get('ojs_url'):
               dotenv.set_key(dotenv_file, "OJS", st.session_state.ojs_url, quote_mode='never')
          if creds.get('ojs_user'):
               dotenv.set_key(dotenv_file, "OJS_user", st.session_state.ojs_user, quote_mode='never')
          if creds.get('ojs_pass'):
               dotenv.set_key(dotenv_file, "OJS_pass", st.session_state.ojs_pass, quote_mode='never')
          if creds.get('ojs_key'):
               dotenv.set_key(dotenv_file, "OJS_key", st.session_state.ojs_key, quote_mode='never')
          if creds.get('dspace_url'):
               dotenv.set_key(dotenv_file, "DSPACE", st.session_state.dspace_url, quote_mode='never')
          if creds.get('dspace_user'):
               dotenv.set_key(dotenv_file, "DSPACE_user", st.session_state.dspace_user, quote_mode='never')
          if creds.get('dspace_pass'):
               dotenv.set_key(dotenv_file, "DSPACE_pass", st.session_state.dspace_pass, quote_mode='never')
          dotenv.load_dotenv(dotenv_file, override=True)
with tab2:
     st.write("Logs")
     logs_content = tools.get_file_content_as_bytes(LOGS_PATH)
     st.download_button(
          label="Download Logs",
          data=logs_content,
          file_name="logs.log",
          mime="text/plain"
     )
with tab3:
     st.write("Agendamento de tarefas")
     st.write("Aqui você pode configurar o horário de execução das tarefas diárias.")
     on = st.toggle("Editar horário de execução", key='timer_config')
     if st.session_state.timer_config:
          creds['Hour'] = st.text_input("Hora", placeholder=os.getenv('ROUTINE_HOUR'), key='routine_hour')
          creds['Minute'] = st.text_input("Minuto", placeholder=os.getenv('ROUTINE_MINUTE'), key='routine_minute')
     if st.button('Salvar novo horário'):
          if creds.get('Hour'):
               dotenv.set_key(dotenv_file, "ROUTINE_HOUR", st.session_state.routine_hour, quote_mode='never')
          if creds.get('Minute'):
               dotenv.set_key(dotenv_file, "ROUTINE_MINUTE", st.session_state.routine_minute, quote_mode='never')
          dotenv.load_dotenv(dotenv_file, override=True)
          routine_scheduler.remove_actual_routine()
          routine_scheduler.config_routine()
          st.write("Horário de execução das tarefas diárias atualizado com sucesso!")
with tab4:
     st.write("Acessos")
     st.write("Altere as credenciais de acesso ao sistema.")
     st.toggle("Editar credenciais privadas", key='sys_creds')
     if st.session_state.sys_creds:
          creds['sys_user'] = st.text_input("Usuário do sistema", placeholder=os.getenv('SYS_USER'), key='sys_user')
          creds['sys_pass'] = st.text_input("Senha do sistema", placeholder=os.getenv('SYS_PASS'), key='sys_pass')
     if st.button('Salvar novas credenciais do sistema'):
          if creds.get('sys_user'):
               dotenv.set_key(dotenv_file, "SYS_USER", st.session_state.sys_user, quote_mode='never')
          if creds.get('sys_pass'):
               dotenv.set_key(dotenv_file, "SYS_PASS", st.session_state.sys_pass, quote_mode='never')
          dotenv.load_dotenv(dotenv_file, override=True)
          st.success("Credenciais do sistema atualizadas com sucesso!")