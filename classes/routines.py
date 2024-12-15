from apscheduler.schedulers.background import BackgroundScheduler
from dotenv import find_dotenv, load_dotenv
import os
import sys
import pytz
from datetime import datetime, timedelta

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), os.path.pardir)))

from constants.constants import LOGS_LEVEL, LOGS_PATH
from loguru import logger

logger.remove()
logger.add(LOGS_PATH,
           level=LOGS_LEVEL,
           mode='a',
           rotation='5 MB'
           )

class ROUTINE_SCHEDULER:
    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self.config_routine()
        self.scheduler.start()

    def rotina_diaria(self):
        from flow.report_flow import ojs_flow
        ojs_flow()
        print("Rotina diária rodando")
        logger.info("Rotina diária autoática rodando")

    def config_routine(self):
        dotenv_file = find_dotenv()
        load_dotenv(dotenv_file)
        env_hour = os.getenv('ROUTINE_HOUR')
        env_minute = os.getenv('ROUTINE_MINUTE')
        
        gmt_3 = pytz.timezone('Etc/GMT+3')
        local_tz = pytz.timezone(os.getenv('TZ', 'UTC'))  # Default to UTC if TZ is not set
        gmt_3_time = datetime.now(gmt_3).replace(hour=int(env_hour), minute=int(env_minute), second=0, microsecond=0)
        local_time = gmt_3_time.astimezone(local_tz)
        self.remove_actual_routine()
        
        self.scheduler.add_job(self.rotina_diaria, 'cron',hour=local_time.hour, minute=local_time.minute)
        logger.info(f"Rotina diária agendada para as {env_hour}h{env_minute}min")

    def remove_actual_routine(self):
        self.scheduler.remove_all_jobs()
        logger.info("Rotina diária removida com sucesso")

routine_scheduler = ROUTINE_SCHEDULER()


