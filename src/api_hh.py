import requests

from src.api_vacancies import ApiVacancy


class HeadHunterAPI(ApiVacancy):
    """Класс для работы с API HeadHunter (api.hh.ru)"""

    def __init__(self) -> None:
        """Инициализация класса HeadHunterAPI"""
        self.__headers = {"User-Agent": "HH-User-Agent"}
        self.__params = {"text": "", "page": 0, "per_page": 10, "area": 113}

    def _connect_to_api(self) -> dict:
        """Подключение к API hh.ru"""
        response = requests.get(self.__url, headers=self.__headers, params=self.__params)
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Ошибка запроса к серверу: {response.status_code}")
            return {"items": {}}

    def get_id_company(self, request_text: str) -> str:
        """Метод получения ID компании в hh.ru. В случае отсутствия компании, вернет пустую строку."""
        request_text = request_text.lower()
        self.__url = "https://api.hh.ru/employers"
        self.__params = {"text": request_text, "page": 0, "per_page": 10, "area": 113}
        self.__params["sort_by"] = "by_vacancies_open"
        __company_tmp = self._connect_to_api().get("items")
        for company in __company_tmp:
            if company.get("name").lower() == request_text:
                return company.get("id")
        return ""

    def get_vacancies(self, company_id: str, number_of_vacancies: int = 20) -> list[dict]:
        """Метод получения n вакансий компании c id в hh.ru. Возвращает список словарей
        с ключами vacancy_id, employer_id, name, salary, vacancy_url"""
        self.__url = "https://api.hh.ru/vacancies"
        self.__params = {"employer_id": company_id, "page": 0, "per_page": number_of_vacancies, "area": 113}

        # Забирает данные в формате списка словарей из ключа items
        __vacancies_tmp = self._connect_to_api().get("items")

        # Преобразуем данные из списка словарей в словарь
        # со значениями vacancy_id, employer_id, name, salary, vacancy_url
        vacancies = []
        for item in __vacancies_tmp:
            vacancies.append(
                {
                    "vacancy_id": item.get("id"),
                    "employer_id": item.get("employer").get("id"),
                    "vacancy_name": item.get("name"),
                    "salary": (
                        item.get("salary").get("from")
                        if item.get("salary") and item.get("salary").get("from")
                        else "0"
                    ),
                    "vacancy_url": item.get("alternate_url"),
                }
            )
        return vacancies


if __name__ == "__main__":
    # Проверка работоспособности методов класса HeadHunterAPI
    hh_api = HeadHunterAPI()

    company = "Автореал"
    company_id = hh_api.get_id_company(company)
    print(f"Список вакансий компании {company} с ID {company_id}")

    if company_id:
        for item in hh_api.get_vacancies(company_id):
            print(f"{item["vacancy_id"]} {item["employer_id"]} {item["name"]} {item["salary"]} {item["vacancy_url"]}")
