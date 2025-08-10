import psycopg2

from src.api_hh import HeadHunterAPI
from src.db_manager import DBCreator, DBSaver, DBManager
from src.utils import load_companies, load_db_settings, validation_companies



def user_interaction():
    """Функция для взаимодействия с пользователем"""

    # Список компаний: загружаем из файла настроек setting.ini
    companies_tmp = load_companies('settings.ini', 'Companies', 'for_search').split(';')

    # Создание экземпляра класса для работы с API hh.ru
    hh_api = HeadHunterAPI()

    # Создание экземпляра класса для создания баз данных и таблиц
    db_settings = load_db_settings()
    db_creator = DBCreator(**db_settings)

    # Создание экземпляра класса для работы с базой данных
    db_manager = DBManager(**db_settings)

    user_choice = "" # Переменная выбора пользователя

    while True:
        if user_choice:
            input("Для продолжения нажмите Enter ")
        print('-' * 120)
        print(
            '''1. Поиск вакансии на hh.ru  (наполнение ими БД)
2. Получить список всех компаний из БД
3. Получить список всех вакансий из БД
4. Средняя зарплата вакансий в БД (без учета не указанных ЗП)
5. Получить список вакансий с ЗП выше средней (без учета не указанных ЗП)
6. Поиск вакансий по ключевому слову в названии
7. Очистить базу данных
8. Завершить работу'''
        )

        # Проверка на существование базы данных
        has_db_created = db_creator.checking_existence_db()
        if not has_db_created:
            print("\033[91m" + f"!!!База данных {db_settings.get("database")} не создана!" + "\033[0m")
            if user_choice in ["2", "3", "4", "5", "6", "7"]:
                print("\033[91m" + f"Пункт {user_choice} не доступен" + "\033[0m")

        user_choice = input('Введите номер пункта: ')
        if not has_db_created and user_choice in ["2", "3", "4", "5", "6", "7"]:
            continue

        if user_choice == "1":
            if not has_db_created: # Если база данных не создана, то создаем её и таблицы в ней
                db_creator.create_db()
                db_creator.create_table_companies()
                db_creator.create_table_vacancies()

            print(f'''Введите список компаний для поиска вакансий (через запятую "," без пробелов между компаниями).
Либо используйте стандартный список компаний ({','.join(companies_tmp)}), нажав Enter: ''')
            user_input = input(">>> ")
            if user_input:
                companies_tmp = user_input.split(',')
            companies_tmp.sort()

            # Валидация компаний: есть ли такая на hh.ru
            companies = validation_companies(companies_tmp)

            number_of_vacancies = input(f'Введите максимальное значение вакансий для загрузки с hh.ru (по умолчанию - 20): ')
            if not number_of_vacancies:
                number_of_vacancies = 20

            vacancies = [] # Список всех вакансий по заданным вакансиям
            for company in companies:
                vacancies.extend(hh_api.get_vacancies(company["company_id"], number_of_vacancies))

            print('\033[92m' + "Компании и вакансии получены .... OK" + '\033[0m')

            # Создание экземпляра класса для сохранения данных в базу данных
            db_save = DBSaver(**db_settings)
            # Сохранение полученных данных в базу данных
            db_save.save_data_table_bd("companies", companies)
            db_save.save_data_table_bd("vacancies", vacancies)
            print('\033[92m' + "Компании и вакансии сохранены в БД .... OK" + '\033[0m')

        elif user_choice == "2":


        elif user_choice == "8":
            print("Выход из программы")
            break



        #     vacancies = hh_api.get_vacancies(search_query, 5)
        #     count = work_file.add_to(vacancies)
        #     print(
        #         f"Найдено {len(vacancies)} вакансий. В файл добавлено {count} вакансий."
        #         f" Дубликатов: {len(vacancies) - count}"
        #     )
        # elif user_choice == "2":
        #     user_choice = int(input("Введите количество вакансий N: "))
        #     top_n = get_top_n_vacancies(work_file.get_data, user_choice)
        #     for vac in top_n:
        #         print(vac)
        # elif user_choice == "3":
        #     user_choice = input("Введите слово для поиска в описании вакансии: ")
        #     filter_vacancy = vacancies_by_keyword(work_file.get_data, user_choice)
        #     print(f"По запросу '{user_choice}' найдено {len(filter_vacancy)} вакансий:")
        #     for vac in filter_vacancy:
        #         print(vac)
        # elif user_choice == "4":
        #     user_choice = input("Введите ID вакансии для удаления (* - удалить все): ")
        #     result = work_file.del_data(user_choice)
        #     print("Данные удалены успешно" if result else "!Данные НЕ удалены!")
        # elif user_choice == "5":
        #     print("Выход из программы")
        #     break
        # else:
        #     print("!ОШИБКА ввода!\n")


if __name__ == "__main__":
    user_interaction()
