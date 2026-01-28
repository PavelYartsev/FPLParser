import os

import pandas as pd
from colorama import init, Fore

import Common

init(autoreset=True)


# Выдает все данные по игроку, такие как общую текущую статистику и исторические данные: статистику по каждому
# сыгранному туру и предстоящее расписание игр

def return_all_player_stats_by_name():
    while True:
        player_name = input(
            Fore.GREEN + "Введите имя игрока. Имя должно совпадать с именем в карточке футболиста в FPL: ")
        all_historical_data_json = Common.return_players_historical_stats(player_name)
        player_data = Common.df_cleaned_players_data[Common.df_cleaned_players_data['web_name'] == player_name]
        if all_historical_data_json:
            Common.df_cleaned_upcoming_players_fixtures = Common.save_cleaned_historical_data_to_dataframe('fixtures',
                                                                                                           player_name)
            Common.df_cleaned_players_historical_data = Common.save_cleaned_historical_data_to_dataframe('history',
                                                                                                 player_name)
            Common.df_cleaned_last_seasons_data = Common.save_cleaned_historical_data_to_dataframe('history_past',
                                                                                           player_name)
            print("Данные по предстоящему календарю: ", Common.df_cleaned_upcoming_players_fixtures,
                  "Статистика по сыгранным турам: ", Common.df_cleaned_players_historical_data,
                  "Статистика прошлых сезонов: ", Common.df_cleaned_last_seasons_data,
                  "Общая статистика игрока в текущем сезоне: ", Common.transform_players_df_columns(player_data),sep="\n\n")
            return None

        else:
            print(Fore.RED + "Вы ввели неверное имя игрока. Проверьте имя игрока в карточке FPL и повторите ввод для "
                             "получения данных.")
            print(
                Fore.GREEN + "Либо вы можете посмотреть справочник игроков здесь.Поиск осуществляется по полю \"web_name\". Хотите?(да/нет)")
            answer = input()
            if answer == 'да':
                print(Common.df_cleaned_players_data[['first_name', 'second_name', 'web_name']])
                retry = input(Fore.GREEN + "Хотите повторить ввод данных? (да/нет): ").strip().lower()
                if retry != 'да':
                    return None
            else:
                return None


# Возвращает общую статистику игроков одной позиции внутри команды или общую статистику всей команды с сортировкой
# игроков по позиции
def return_team_players_data_by_position():
    if Common.teams_dict is None:
        Common.prepare_data()
    while True:
        team_name = input(Fore.GREEN + "Введите название команды: ").strip()
        if not team_name:
            print(Fore.RED + 'Необходимо ввести имя команды.')
            retry = input(Fore.GREEN + "Хотите повторить ввод данных? (да/нет): ").strip().lower()
            if retry != 'да':
                return None
        elif team_name in Common.teams_dict.keys():
            team_data = Common.return_team_players_stats(team_name)
            break
        else:
            print(Fore.RED + "Вы ввели неверное название команды")
            retry = input(Fore.GREEN + "Хотите повторить ввод данных? (да/нет): ").strip().lower()
            if retry != 'да':
                return None
    while True:
        position = input(Fore.GREEN + "Введите позицию игроков(GKP, DEF, MID, FWD, ALL): ")
        if position:
            match position:
                case "GKP":
                    players_position_stats = team_data[team_data['position'] == Common.Position.GKP.name]
                    break
                case "DEF":
                    players_position_stats = team_data[team_data['position'] == Common.Position.DEF.name]
                    break
                case "MID":
                    players_position_stats = team_data[team_data['position'] == Common.Position.MID.name]
                    break
                case "FWD":
                    players_position_stats = team_data[team_data['position'] == Common.Position.FWD.name]
                    break
                case "ALL":
                    players_position_stats = team_data
                    break
                case _:
                    print(Fore.RED + "Вы неверно ввели имя позиции. Допустимые значения: GKP, DEF, MID, FWD")
                    retry = input(Fore.GREEN + "Хотите повторить ввод данных? (да/нет): ").strip().lower()
                    if retry != 'да':
                        return None
        else:
            print(Fore.RED + "Необходимо указать позицию для сортировки")
            retry = input(Fore.GREEN + "Хотите повторить ввод данных? (да/нет): ").strip().lower()
            if retry != 'да':
                return None
    # print(players_position_stats)
    return players_position_stats


# Выводит на экран общую статистику игроков одной позиции внутри команды
def print_team_players_data_by_position():
    players_position_stats = return_team_players_data_by_position()
    if players_position_stats is None:
        print(Fore.RED + 'Вы ввели некорректные данные.Попробуейте повторить ввод заново')
    else:
        print(players_position_stats)


# Возвращает общую статистику игроков всех команд для указанной игровой позиции
def return_all_players_data_by_position():
    player_data = Common.transform_players_df_columns(Common.df_cleaned_players_data)
    while True:
        position = input(Fore.GREEN + "Введите позицию игроков(GKP, DEF, MID, FWD, ALL): ")
        if position:
            match position:
                case "GKP":
                    players_position_stats = player_data[player_data['position'] == Common.Position.GKP.name]
                    break
                case "DEF":
                    players_position_stats = player_data[player_data['position'] == Common.Position.DEF.name]
                    break
                case "MID":
                    players_position_stats = player_data[player_data['position'] == Common.Position.MID.name]
                    break
                case "FWD":
                    players_position_stats = player_data[player_data['position'] == Common.Position.FWD.name]
                    break
                case "ALL":
                    players_position_stats = player_data
                    break
                case _:
                    print(Fore.RED + "Вы неверно ввели имя позиции. Допустимые значения: GKP, DEF, MID, FWD, ALL")
                    retry = input(Fore.GREEN + "Хотите повторить ввод данных? (да/нет): ").strip().lower()
                    if retry != 'да':
                        return None
        else:
            print(Fore.RED + "Необходимо указать позицию для сортировки")
            retry = input(Fore.GREEN + "Хотите повторить ввод данных? (да/нет): ").strip().lower()
            if retry != 'да':
                return None
    return players_position_stats


# Выводит на экран общую статистику игроков всех команд для указанной игровой позиции
def print_all_players_data_by_position():
    players_position_stats = return_all_players_data_by_position()
    if players_position_stats is None:
        print(Fore.RED + 'Вы ввели некорректные данные.Попробуейте повторить ввод заново')
    else:
        print(players_position_stats)


# Выполняет сортировку игроков одной позиции по указанному параметру. Может выдать информацию по одной команде или
# лиге в целом
def return_sorted_players_data():
    while True:
        data_source = input(
            Fore.GREEN +
            "Если вы хотите получить информацию об игроках внутри одной команды, введите 'team'. "
            "Если вы хотите получить данные обо всех игроках определенной позиции 'all': "
        ).strip()

        if not data_source:
            print(Fore.RED + "Необходимо указать ключ для выборки игроков")
            retry = input(Fore.GREEN + "Хотите повторить ввод данных? (да/нет): ").strip().lower()
            if retry != 'да':
                return None
            continue

        match data_source:
            case "team":
                df = return_team_players_data_by_position()
            case "all":
                df = return_all_players_data_by_position()
            case _:
                print(Fore.RED + "Вы неверно ввели ключ для выборки игроков")
                retry = input(Fore.GREEN + "Хотите повторить ввод данных? (да/нет): ").strip().lower()
                if retry != 'да':
                    return None
                continue

        # если дошли сюда — df получен, выходим из первого цикла
        break

    if df is None:
        return None

    while True:
        sort_fields = pd.read_csv(os.path.join(Common.data_dir, 'sorting.csv'))
        print("Список полей, доступных для сортировки:")
        Common.print_csv(sort_fields)
        sort_key = input(Fore.GREEN + "Введите параметр для сортировки игроков: ")
        if sort_key in df.columns:
            df_sorted = df.sort_values(by=sort_key, ascending=False)
            print(df_sorted[['web_name', 'team', sort_key]])
            return df_sorted
        else:
            print(Fore.RED + "Вы ввели неверное значение поля.")
            # print(*df.columns.tolist(), sep='\n')
            retry = input(Fore.GREEN + "\nХотите повторить ввод данных? (да/нет): ").strip().lower()
            if retry != 'да':
                return None


# Common.prepare_data()
# return_sorted_players_data()
# return_all_players_data_by_position()
# return_all_player_stats_by_name()
# return_team_players_data_by_position()
# return_all_player_stats_by_name()
print_team_players_data_by_position()
# return_sorted_players_data()