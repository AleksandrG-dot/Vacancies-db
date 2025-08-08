from abc import ABC, abstractmethod


class ApiVacancy(ABC):
    """Родительский класс взаимодействия с агрегаторами вакансий по API"""

    @abstractmethod
    def _connect_to_api(self):
        """Метод подключение к API"""
        pass

    @abstractmethod
    def get_id_company(self, request_text):
        """Метод получения ID компании в сервисе. В случае отсутствия компании, вернет пустую строку."""
        pass

    @abstractmethod
    def get_vacancies(self, request_text):
        """Метод получения данных о вакансии"""
        pass
