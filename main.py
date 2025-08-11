from src.api_hh import HeadHunterAPI
from src.db_manager import DBCreator, DBManager, DBSaver
from src.utils import load_companies, load_db_settings, validation_companies


def user_interaction():
    """Функция для взаимодействия с пользователем"""

    # Список компаний: загружаем из файла настроек setting.ini
    companies_tmp = load_companies("settings.ini", "Companies", "for_search").split(";")

    # Создание экземпляра класса для работы с API hh.ru
    hh_api = HeadHunterAPI()

    # Создание экземпляра класса для создания баз данных и таблиц
    db_settings = load_db_settings()
    db_creator = DBCreator(**db_settings)

    # Создание экземпляра класса для работы с базой данных
    db_manager = DBManager(**db_settings)

    user_choice = ""  # Переменная выбора пользователя

    while True:
        if user_choice:
            input("\033[93m" + "Для продолжения нажмите Enter... " + "\033[0m")
        print("-" * 120)
        print(
            """1. Поиск вакансии на hh.ru  (наполнение ими БД)
2. Получить список всех компаний из БД
3. Получить список всех вакансий из БД
4. Средняя зарплата вакансий в БД (без учета не указанных ЗП)
5. Получить список вакансий с ЗП выше средней по всем вакансиям из БД
6. Поиск вакансий по ключевому слову в названии
7. Удалить базу данных
8. Завершить работу"""
        )

        # Проверка на существование базы данных
        has_db_created = db_creator.checking_existence_db()
        if not has_db_created:
            print("\033[91m" + f"!!!База данных {db_settings.get("database")} не создана!" + "\033[0m")

        user_choice = input("Введите номер пункта: ")
        print()
        if not has_db_created and user_choice in ["2", "3", "4", "5", "6", "7"]:
            print("\033[91m" + f"Пункт {user_choice} не доступен" + "\033[0m")
            continue

        if user_choice == "1":
            if not has_db_created:  # Если база данных не создана, то создаем её и таблицы в ней
                db_creator.create_db()
                db_creator.create_table_companies()
                db_creator.create_table_vacancies()

            print(
                f"""Введите список компаний для поиска вакансий (через запятую "," без пробелов между компаниями).
Либо используйте стандартный список компаний ({','.join(companies_tmp)}), нажав Enter: """
            )
            user_input = input(">>> ")
            if user_input:
                companies_tmp = user_input.split(",")
            companies_tmp.sort()

            # Валидация компаний: есть ли такая на hh.ru
            companies = validation_companies(companies_tmp)
            print("\033[92m" + "Компании существуют .... OK" + "\033[0m")

            number_of_vacancies = input(
                "Введите максимальное значение вакансий для загрузки с hh.ru (по умолчанию - 20): "
            )
            if not number_of_vacancies:
                number_of_vacancies = 20

            print("\033[92m" + "Старт получения вакансий с hh.ru. Подождите... " + "\033[0m")
            vacancies = []  # Список всех вакансий по заданным вакансиям
            for company in companies:
                vacancies.extend(hh_api.get_vacancies(company["company_id"], number_of_vacancies))

            print("\033[92m" + "Компании и вакансии получены .... OK" + "\033[0m")

            # Создание экземпляра класса для сохранения данных в базу данных
            db_save = DBSaver(**db_settings)
            # Сохранение полученных данных в базу данных
            db_save.save_data_table_bd("companies", companies)
            db_save.save_data_table_bd("vacancies", vacancies)
            print("\033[92m" + "Компании и вакансии сохранены в БД .... OK" + "\033[0m")

        elif user_choice == "2":
            user_choice_p2 = input(
                """Сортировать по названию?
(1 - в алфавитном порядке, 2 - обратный порядок, любое_значение - без сортировки): """
            )
            if user_choice_p2.strip() == "1":
                print(db_manager.get_companies_and_vacancies_count(sort_by_name=True))
            elif user_choice_p2.strip() == "2":
                print(db_manager.get_companies_and_vacancies_count(sort_by_name=True, ascending_order=False))
            else:
                print(db_manager.get_companies_and_vacancies_count())

        elif user_choice == "3":
            print(db_manager.get_all_vacancies().to_string(justify="center"))
        elif user_choice == "4":
            print(f"Средняя зарплата (без учета не указанных ЗП) составляет: {db_manager.get_avg_salary()}")

        elif user_choice == "5":
            salary_avg_db, vacancies_list = db_manager.get_vacancies_with_higher_salary()
            print(f"Средняя зарплата по всем вакансиям из БД составляет: {salary_avg_db}")
            print(vacancies_list.to_string(justify="center", index=False))

        elif user_choice == "6":
            word = input("Введите слово для поиска: ")
            answer = db_manager.get_vacancies_with_keyword(word)
            print(f"По запросу '{word}' найдено {len(answer)} вакансий:")
            if len(answer) > 0:
                print(answer.to_string(justify="center", index=False))

        elif user_choice == "7":
            print("Вы действительно хотите удалить базу данных?")
            user_choice_p7 = input(
                f"!!! Для подтверждения удаления введите название базы данных '{db_settings.get("database")}': "
            )
            if user_choice_p7 == db_settings.get("database"):
                db_creator.delete_db()
                print("База данных успешно удалена!")
            else:
                print("База данных НЕ удалена!")

        elif user_choice == "8":
            print("Выход из программы")
            break

        else:
            print("!ОШИБКА ввода!\n")


if __name__ == "__main__":
    user_interaction()
