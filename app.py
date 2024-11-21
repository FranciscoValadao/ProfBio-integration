import streamlit as st
from classes.routines import routine_scheduler
import debugpy

pg = st.navigation([st.Page("navigation/home_page.py", title="Home Page"),
                    st.Page("navigation/reports_page.py", title="Relatórios"),
                    st.Page("navigation/config_page.py", title="Configurações e acesso")
                     ])
pg.run()
try:
    if not routine_scheduler.scheduler.get_jobs():
        routine_scheduler.config_routine()
    else:
        pass
except Exception as e:
    print(f"Erro ao estabelecer rotina diária na inicialização do serviço: {e}")
    pass

try:
    debugpy.listen(5678)
    debugpy.wait_for_client()
except:
    pass
