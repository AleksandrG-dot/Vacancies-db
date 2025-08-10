import psycopg2
import pandas as pd


class DBCreator:
    """Класс для создания баз данных и таблиц, а так же их удаления и проверки существования."""

    def __init__(self, host: str, database: str, user: str, password: str, port: int = 5432) -> None:
        self._host = host
        self._database = database
        self._user = user
        self._password = password
        self._port = port

    def checking_existence_db(self) -> bool:
        """Метод проверки существования базы данных"""
        conn = psycopg2.connect(
            host=self._host,
            user=self._user,
            password=self._password,
            port=self._port
        )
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
            print("\033[91m" + 'Не удалось проверить существование БД.')
            Exception(f"Обнаружена ошибка {e}" + "\033[0m")
            result = False
        finally:
            conn.close()
        return result

    def create_db(self) -> None:
        """Метод для создания базы данных"""
        conn = psycopg2.connect(
            host=self._host,
            user=self._user,
            password=self._password,
            port=self._port,
        )
        conn.autocommit = True
        cur = conn.cursor()
        cur.execute(f"DROP DATABASE IF EXISTS {self._database}")
        cur.execute(f"CREATE DATABASE {self._database}")
        # conn.commit()
        cur.close()
        conn.close()

    def delete_db(self) -> None:
        """Метод для удаления базы данных"""
        conn = psycopg2.connect(
            host=self._host,
            user=self._user,
            password=self._password,
            port=self._port
        )
        conn.autocommit = True
        cur = conn.cursor()
        cur.execute(f"DROP DATABASE IF EXISTS {self._database}")
        # conn.commit()
        cur.close()
        conn.close()

    def _query_sql_db(self, query) -> None:
        """Метод для выполнения SQL-запросов."""
        conn = psycopg2.connect(
            host=self._host,
            database=self._database,
            user=self._user,
            password=self._password,
            port=self._port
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
                    name VARCHAR(255) NOT NULL,
                    salary INT NOT NULL,
                    vacancy_url VARCHAR,

                    CONSTRAINT pk_vacancies_vacancy_id PRIMARY KEY (vacancy_id),
                    CONSTRAINT fk_vacancies_employer_id FOREIGN KEY (employer_id) REFERENCES companies(company_id)
                );
            """
        self._query_sql_db(query)


class DBSaver:
    """Класс для заполнения базы данных."""

    def __init__(self, host: str, database: str, user: str, password: str, port: int = 5432) -> None:
        """Метод для инициализации объектов класса."""
        self._host = host
        self._database = database
        self._user = user
        self._password = password
        self._port = port

    # def save_data_to_companies(self, companies: list[dict[str, Any]]) -> None:
    #     """Метод для заполнения таблицы компаний."""
    #     conn = psycopg2.connect(
    #         host=self._host,
    #         database=self._database,
    #         user=self._user,
    #         password=self._password,
    #         port=self._port
    #     )
    #
    #     with conn.cursor() as cur:
    #         for company in companies:
    #             cur.execute(
    #                 """
    #                 INSERT INTO companies (company_id, company_name, company_url)
    #                 VALUES (%s, %s, %s)
    #                 """,
    #                 (company.get("id"), company.get("name"), company.get("url")),
    #             )
    #
    #     conn.commit()
    #     conn.close()
    #
    # def save_data_to_vacancies(self, vacancies: list[dict[str, Any]]) -> None:
    #     """Метод для заполнения таблицы вакансий."""
    #     # список словарей c ключами vacancy_id, employer_id, name, salary, vacancy_url
    #     conn = psycopg2.connect(
    #         host=self._host,
    #         database=self._database,
    #         user=self._user,
    #         password=self._password,
    #         port=self._port
    #     )
    #
    #     try:
    #         with conn:
    #             with conn.cursor() as cur:
    #                 for vacancy in vacancies:
    #                     cur.execute(
    #                         """
    #                         INSERT INTO vacancies (company_id, vacancy_name, salary, vacancy_url)
    #                         VALUES (%s, %s, %s, %s)
    #                         """,
    #                         (
    #                             vacancy.get("company_id"),
    #                             vacancy.get("name"),
    #                             vacancy.get("salary"),
    #                             vacancy.get("url"),
    #                         ),
    #                     )
    #     except Exception as e:
    #         print("\033[91m" + 'Данные в таблицу вакансий не сохранены')
    #         print(f"Обнаружена ошибка {e}" + "\033[0m")
    #     finally:
    #         conn.close()

    def save_data_table_bd(self, table_name, data: list[dict]) -> None:
        """Метод для заполнения таблиц в БД."""
        conn = psycopg2.connect(
            host=self._host,
            database=self._database,
            user=self._user,
            password=self._password,
            port=self._port
        )

        try:
            with conn:
                with conn.cursor() as cur:
                    for item in data:
                        query = f"INSERT INTO {table_name} ({", ".join((item.keys()))}) VALUES ({", ".join(["%s"] * len(item.keys()))}) ON CONFLICT DO NOTHING;"
                        cur.execute(query, list(item.values()))
                        # rows = cur.fetchall()
                        # for row in rows:
                        #     print(row)
        except Exception as e:
            print("\033[91m" + f"Данные в таблицу {table_name} не сохранены")
            print(f"Обнаружена ошибка {e}" + "\033[0m")
            print(f"Запрос: {query}, {list(item.values())}")
        finally:
            conn.close()






if __name__ == "__main__":
    db = DBCreator(host="localhost",database="vacancies_db",user="postgres",password="...")
    print(db.checking_existence_db())
    db.create_db()
    db.create_table_companies()
    db.create_table_vacancies()
