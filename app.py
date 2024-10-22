import streamlit as st
import debugpy

pg = st.navigation([st.Page("navigation/home_page.py", title="Home Page"),
                    st.Page("navigation/reports_page.py", title="Relatórios"),
                    st.Page("navigation/config_page.py", title="Configurações e acesso")
                     ])
pg.run()

try:
    debugpy.listen(5678)
    debugpy.wait_for_client()
except:
    pass
