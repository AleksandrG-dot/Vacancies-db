import configparser
import os
from dotenv import load_dotenv

from src.api_hh import HeadHunterAPI


def load_companies(file_ini: str, section: str, option: str) -> str:
    """ Функция возвращает список компаний из файла settings.ini """
    config = configparser.ConfigParser()
    config.read(file_ini, encoding='utf-8')
    return config.get(section, option)

def load_db_settings() -> dict:
    """ Функция возвращает настройки сервера PostgreSQL из файла .env """
    load_dotenv()
    return dict(host=os.getenv("DATABASE_HOST"),
                       database=os.getenv("DATABASE_NAME"),
                       user=os.getenv("DATABASE_USER"),
                       password=os.getenv("DATABASE_PASSWORD"),
                       port=int(os.getenv("DATABASE_PORT"))
                       )

def validation_companies(companies_tmp: list) -> list[dict]:
    """Метод валидации компаний: есть ли такая на hh.ru.
    Возвращает список словарей {"company_id": <company_id>, "company_name": <company_name>}"""
    hh_api = HeadHunterAPI()
    companies = []  # Список валидированных компаний
    for company in companies_tmp:
        while True:
            company_id_tmp = hh_api.get_id_company(company)  # Ищет ID компании на hh.ru
            if company_id_tmp:
                companies.append({"company_id": company_id_tmp, "company_name": company})
                break
            else:
                company = input(f"Компания '{company}' не найдена, введите другую (Enter - пропуск): ")
                if not company:
                    break
    return companies
