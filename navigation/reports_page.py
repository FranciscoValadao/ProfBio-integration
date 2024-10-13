import streamlit as st

st.set_page_config(page_title='Acompanhamento de submissões', page_icon=':checkered_flag:')
st.subheader('Neste menu você pode iniciar o fluxo de checagem de submissões ao OJS e transferência para o Dspace', divider="green")
col1, col2 = st.columns(2)

with col1:
    st.write('Acompanhamento de submissões')
    st.write('Clique no botão abaixo para iniciar o fluxo de checagem de submissões')
    st

    if st.button('Checar submissões'):
        pass
