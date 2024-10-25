import streamlit as st
from utils.front import generate_frontend_backgrounds
import flow.report_flow as flow
from classes.sub_manager import RegisterRun

st.set_page_config(page_title='Acompanhamento de submissões', page_icon=':checkered_flag:')
page_img_background =  generate_frontend_backgrounds()
st.markdown(page_img_background, unsafe_allow_html=True)

st.markdown(page_img_background, unsafe_allow_html=True)
st.subheader('Neste menu você pode iniciar o fluxo de checagem de submissões ao OJS e transferência para o Dspace', divider="green")
runner = RegisterRun()
st.write(f'Data da última execução da integração: {runner.retrieve_last_date()}')
st.write('Status na última execução:')
last_run_status = runner.retrieve_content_as_dataframe()
st.dataframe(last_run_status, hide_index=True)



st.markdown('### Fluxo De Integração')
st.info("""Ao clicar no botão abaixo, o fluxo de integração será iniciado, e seguirá os seguintes passos:\n
        
        Passo 1: Coletar todas as submissões do OJS e separá-las por status
    Passo 2: Coletar e organizar os metadados de cada submissão
    Passo 3: Enviar as submissões para o Dspace
    Passo 4: Atualizar o registro de execução e gerar o relatório da sessão
        """)
if st.button('Iniciar Fluxo'):
    relat_name = None
    st.write('Fluxo iniciado...')
    with st.spinner('Aguarde...'):
        relat_name = flow.ojs_flow()
        if relat_name:
            st.success('Fluxo concluído com sucesso!')
            st.download_button('Baixar Relatório', 'reports/relat_name')