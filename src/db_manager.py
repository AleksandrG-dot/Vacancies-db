import pandas as pd
import psycopg2

from src.db import CreatorForDB, ManagerForDB, SaverForDB


class DBCreator(CreatorForDB):
    """Класс для создания баз данных и таблиц, а так же их удаления и проверки существования."""

    def __init__(self, host: str, database: str, user: str, password: str, port: int = 5432) -> None:
        """Метод для инициализации объектов класса."""
        self._host = host
        self._database = database
        self._user = user
        self._password = password
        self._port = port

    def checking_existence_db(self) -> bool:
        """Метод проверки существования базы данных."""
        conn = psycopg2.connect(host=self._host, user=self._user, password=self._password, port=self._port)
        try:
            with conn:
                with conn.cursor() as cur:
                    cur.execute(f"SELECT datname FROM pg_database WHERE lower(datname) = lower('{self._database}')")
                    answer = cur.fetchall()
                    if answer:
                        result = True
                    else:
                        result = False
        except Exception as e:
            print("\033[91m" + "Не удалось проверить существование БД.")
            Exception(f"Обнаружена ошибка {e}" + "\033[0m")
            result = False
        finally:
            conn.close()
        return result

    def create_db(self) -> None:
        """Метод для создания базы данных."""
        conn = psycopg2.connect(host=self._host, user=self._user, password=self._password, port=self._port)
        conn.autocommit = True
        cur = conn.cursor()
        cur.execute(f"DROP DATABASE IF EXISTS {self._database}")
        cur.execute(f"CREATE DATABASE {self._database}")
        # conn.commit()
        cur.close()
        conn.close()

    def delete_db(self) -> None:
        """Метод для удаления базы данных."""
        conn = psycopg2.connect(host=self._host, user=self._user, password=self._password, port=self._port)
        conn.autocommit = True
        cur = conn.cursor()
        cur.execute(f"DROP DATABASE IF EXISTS {self._database}")
        # conn.commit()
        cur.close()
        conn.close()

    def _query_sql_db(self, query: str) -> None:
        """Метод для выполнения SQL-запросов."""
        conn = psycopg2.connect(
            host=self._host, database=self._database, user=self._user, password=self._password, port=self._port
        )
        with conn.cursor() as cur:
            cur.execute(query)

        conn.commit()
        conn.close()

    def create_table_companies(self) -> None:
        """Метод для создания таблицы компаний с полями company_id, company_name."""
        query = """
                CREATE TABLE companies (
                    company_id VARCHAR(15),
                    company_name VARCHAR(255) NOT NULL,

                    CONSTRAINT pk_companies_company_id PRIMARY KEY (company_id)
                );
            """
        self._query_sql_db(query)

    def create_table_vacancies(self) -> None:
        """Метод для создания таблицы вакансий с полями
        vacancy_id, employer_id, name, salary, vacancy_url."""
        query = """
                CREATE TABLE vacancies (
                    vacancy_id VARCHAR(15),
                    employer_id VARCHAR(15),
                    vacancy_name VARCHAR(255) NOT NULL,
                    salary INT NOT NULL,
                    vacancy_url VARCHAR,

                    CONSTRAINT pk_vacancies_vacancy_id PRIMARY KEY (vacancy_id),
                    CONSTRAINT fk_vacancies_employer_id FOREIGN KEY (employer_id) REFERENCES companies(company_id)
                );
            """
        self._query_sql_db(query)


class DBSaver(SaverForDB):
    """Класс для заполнения базы данных."""

    def __init__(self, host: str, database: str, user: str, password: str, port: int = 5432) -> None:
        """Метод для инициализации объектов класса."""
        self._host = host
        self._database = database
        self._user = user
        self._password = password
        self._port = port

    def save_data_table_bd(self, table_name: str, data: list[dict]) -> None:
        """Метод для заполнения таблиц в БД."""
        conn = psycopg2.connect(
            host=self._host, database=self._database, user=self._user, password=self._password, port=self._port
        )

        try:
            with conn:
                with conn.cursor() as cur:
                    for item in data:
                        query = f"""INSERT INTO {table_name} ({", ".join((item.keys()))})
VALUES ({", ".join(["%s"] * len(item.keys()))}) ON CONFLICT DO NOTHING;"""
                        cur.execute(query, list(item.values()))
        except Exception as e:
            print("\033[91m" + f"Данные в таблицу {table_name} не сохранены")
            print(f"Обнаружена ошибка {e}" + "\033[0m")
            print(f"Запрос: {query}, {list(item.values())}")
        finally:
            conn.close()


class DBManager(ManagerForDB):
    """Класс для работы с базой данных."""

    def __init__(self, host: str, database: str, user: str, password: str, port: int = 5432) -> None:
        """Метод для инициализации объектов класса."""
        self._host = host
        self._database = database
        self._user = user
        self._password = password
        self._port = port

    def get_companies_and_vacancies_count(self, sort_by_name: bool = False, ascending_order: bool = True) -> pd:
        """Метод для получения списка всех компаний и количество вакансий у каждой компании."""
        conn = psycopg2.connect(
            host=self._host, database=self._database, user=self._user, password=self._password, port=self._port
        )

        query = """SELECT company_name, COUNT (vacancies.vacancy_name) as vacancies_total
FROM companies
LEFT JOIN vacancies ON companies.company_id = employer_id
GROUP BY company_name"""
        if sort_by_name:
            if ascending_order:
                query += "\nORDER BY company_name"
            else:
                query += "\nORDER BY company_name DESC"
        names = ["Название компании", "Количество вакансий"]

        try:
            with conn:
                with conn.cursor() as cur:
                    cur.execute(query)
                    rows = cur.fetchall()
                    # names = [x[0] for x in cur.description]
                    result = pd.DataFrame(rows, columns=names)
        except Exception as e:
            print(f"\033[91m" + f"Обнаружена ошибка {e}" + "\033[0m")
            print(f"Запрос: {query}")
            result = None
        finally:
            conn.close()
        return result

    def get_all_vacancies(self) -> pd:
        """Метод для получения списка всех вакансий."""
        conn = psycopg2.connect(
            host=self._host, database=self._database, user=self._user, password=self._password, port=self._port
        )
        query = """SELECT company_name, vacancy_name, salary, vacancy_url
FROM companies
LEFT JOIN vacancies ON companies.company_id = employer_id"""
        names = ["Компания", "Вакансия", "Зарплата", "Ссылка на вакансию"]

        try:
            with conn:
                with conn.cursor() as cur:
                    cur.execute(query)
                    rows = cur.fetchall()
                    result = pd.DataFrame(rows, columns=names)
        except Exception as e:
            print(f"\033[91m" + f"Обнаружена ошибка {e}" + "\033[0m")
            print(f"Запрос: {query}")
            result = None
        finally:
            conn.close()
        return result

    def get_avg_salary(self) -> float:
        """Метод для получения средней зарплаты по вакансиям."""
        conn = psycopg2.connect(
            host=self._host, database=self._database, user=self._user, password=self._password, port=self._port
        )
        query = "SELECT AVG(salary) FROM vacancies WHERE salary > 0"

        with conn:
            with conn.cursor() as cur:
                cur.execute(query)
                answer = cur.fetchone()
        conn.close()
        return round(float(answer[0]), 2) if answer[0] != None else 0

    def get_vacancies_with_higher_salary(self) -> float and pd:
        """Метод для получения списка всех вакансий, у которых зарплата выше средней по всем вакансиям."""
        conn = psycopg2.connect(
            host=self._host, database=self._database, user=self._user, password=self._password, port=self._port
        )

        query = f"SELECT vacancy_name, salary, vacancy_url FROM vacancies WHERE salary > (%s) ORDER BY salary"
        query_salary_avg = "SELECT AVG(salary) FROM vacancies"
        names = ["Вакансия", "Зарплата", "Ссылка на вакансию"]

        with conn:
            with conn.cursor() as cur:
                cur.execute(query_salary_avg)
                salary_avg_db = cur.fetchone()  # Средняя зарплата по всем вакансиям в БД

                cur.execute(query, salary_avg_db)
                rows = cur.fetchall()
                result = pd.DataFrame(rows, columns=names)

        conn.close()
        return round(float(salary_avg_db[0]), 2), result

    def get_vacancies_with_keyword(self, key_word: str) -> pd:
        """Метод для получения списка всех вакансий, в названии которых содержится переданное в метод слово."""
        conn = psycopg2.connect(
            host=self._host, database=self._database, user=self._user, password=self._password, port=self._port
        )

        query = f"""SELECT employer_id, vacancy_name, salary, vacancy_url  FROM vacancies
WHERE vacancy_name ILIKE '%{key_word}%'"""
        names = ["ID работодателя", "Вакансия", "Зарплата", "Ссылка на вакансию"]

        with conn:
            with conn.cursor() as cur:
                cur.execute(query)
                rows = cur.fetchall()
                result = pd.DataFrame(rows, columns=names)

        conn.close()
        return result


if __name__ == "__main__":
    # Проверка кода для создания БД и кода для создания таблиц
    db = DBCreator(host="localhost", database="vacancies_db", user="postgres", password="...")
    print(db.checking_existence_db())
    db.create_db()
    db.create_table_companies()
    db.create_table_vacancies()
