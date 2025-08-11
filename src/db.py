from abc import ABC, abstractmethod


class CreatorForDB(ABC):
    """Класс для создания баз данных и таблиц, а так же их удаления и проверки существования."""

    @abstractmethod
    def checking_existence_db(self):
        """Метод проверки существования базы данных"""
        pass

    @abstractmethod
    def create_db(self):
        """Метод для создания базы данных"""
        pass

    @abstractmethod
    def delete_db(self):
        """Метод для удаления базы данных"""
        pass


class SaverForDB(ABC):
    """Класс для заполнения базы данных."""

    @abstractmethod
    def save_data_table_bd(self, table_name, data):
        """Метод для заполнения таблиц в БД."""
        pass


class ManagerForDB(ABC):
    """Класс для работы с базой данных."""

    @abstractmethod
    def get_companies_and_vacancies_count(self):
        """Метод для получения списка всех компаний и количество вакансий у каждой компании"""
        pass

    @abstractmethod
    def get_all_vacancies(self):
        """Метод для получения списка всех вакансий."""
        pass

    @abstractmethod
    def get_avg_salary(self):
        """Метод для получения средней зарплаты по вакансиям."""
        pass

    @abstractmethod
    def get_vacancies_with_higher_salary(self):
        """Метод для получения списка всех вакансий, у которых зарплата выше средней по всем вакансиям"""
        pass

    @abstractmethod
    def get_vacancies_with_keyword(self, key_word):
        """Метод для получения списка всех вакансий, в названии которых содержится переданное в метод слово."""
        pass
