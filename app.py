import streamlit as st
from apscheduler.schedulers.background import BackgroundScheduler
import debugpy

def rotina_diaria():
    from flow.report_flow import ojs_flow
    ojs_flow()
    print("Rotina diária rodando")


pg = st.navigation([st.Page("navigation/home_page.py", title="Home Page"),
                    st.Page("navigation/reports_page.py", title="Relatórios"),
                    st.Page("navigation/config_page.py", title="Configurações e acesso")
                     ])
pg.run()

#TODO passar o horario da execução para uma variavel carregada do .env e a inicalização do scheduler para uma função em config_page
scheduler = BackgroundScheduler()
scheduler.add_job(rotina_diaria, 'cron', hour=23, minute=59)
scheduler.start()

try:
    debugpy.listen(5678)
    debugpy.wait_for_client()
except:
    pass
