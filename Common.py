import json
import os
from enum import Enum

import pandas as pd
import requests

base_url = "https://fantasy.premierleague.com/api/"
fpl_url = base_url + 'bootstrap-static/'
set_piece_url = base_url + 'team/set-piece-notes/'
players_data_url = base_url + 'element-summary/'
fixtures_url = base_url + 'fixtures/'

pd.options.display.max_columns = 1000
pd.options.display.max_rows = 1000
pd.options.display.width = 1000
base_dir = os.path.dirname(os.path.abspath(__file__))
data_dir = os.path.join(base_dir, 'data')
players_useless_columns_csv_path = os.path.join(data_dir, 'players_useless_columns.csv')
teams_useless_columns_csv_path = os.path.join(data_dir, 'teams_useless_columns.csv')
players_stats_useless_columns_csv_path = os.path.join(data_dir, 'players_stats_useless_columns.csv')
fixtures_useless_columns_csv_path = os.path.join(data_dir, 'fixtures_useless_columns.csv')
history_useless_columns_csv_path = os.path.join(data_dir, 'history_useless_columns.csv')
history_past_useless_columns_csv_path = os.path.join(data_dir, 'history_past_useless_columns.csv')

all_fpl_data_json = None
all_players_data_json = None
all_teams_data_json = None
player_stats_names_json = None
df_all_players_data = None
df_all_teams_data = None
df_player_stats_names = None
df_cleaned_players_data = None
df_cleaned_teams_data = None
df_cleaned_upcoming_players_fixtures = None
df_cleaned_players_historical_data = None
df_cleaned_last_seasons_data = None
teams_dict = None


class Position(Enum):
    GKP = 1
    DEF = 2
    MID = 3
    FWD = 4


# Возвращает общую информацию Схема данных: # chips  events  game_settings  game_config  phases  teams  total_players
# elements element_stats  element_types
def return_fpl_data():
    response = requests.get(fpl_url)
    if response.status_code == 200:
        data = response.json()
        return data
    else:
        print("Ошибка загрузки данных")
        return []


# Возвращает все расписание игр сезона
def return_fixtures():
    response = requests.get(fixtures_url)
    if response.status_code == 200:
        data = response.json()
        print(json.dumps(data, indent=4))
        return data
    else:
        print("Ошибка загрузки данных")
        return []


# TODO: Предлагать повторный ввод при ошибке
# Возвращает расписание на конкретный тур по номеру тура
def return_fixture_for_gw():
    event_id = input("Введите номер игровой недели от 1 до 38: ")
    response = requests.get(fixtures_url + '?event=' + str(event_id))
    if response.status_code == 200:
        data = response.json()
        print(json.dumps(data, indent=4))
        return data
    else:
        print("Ошибка загрузки данных")
        return []


# Возвращает исполнителей стандартов для всех команд и новости по ним
# TODO: Добавить валидацию ввода team_name
# TODO: Переписать ввод team_name через input
def return_set_piece_takers(team_name):
    response = requests.get(set_piece_url)
    if response.status_code == 200:
        data = response.json()
    else:
        print("Ошибка загрузки данных")
        return []
    if team_name:
        team_id = return_team_id_by_name(team_name)
        sorted_data = sorted(data['teams'], key=lambda x: x['id'])
        print(json.dumps(sorted_data[team_id - 1], indent=4))
    else:
        print(json.dumps(data, indent=4))


# TODO: Добавить валидацию ввода team_name
# Возвращает id команды по имени
def return_team_id_by_name(team_name):
    global teams_dict
    if teams_dict is None:
        prepare_data()
    team_id = teams_dict.get(team_name, "Команда не найдена")
    return team_id


# Возвращает словарь из имени команды и ее id в системе
def return_all_teams_ids():
    global all_teams_data_json
    global teams_dict
    teams_data = all_teams_data_json
    if teams_data is None:
        prepare_data()
        teams_data = all_teams_data_json
    teams_dict = {}
    for team in teams_data:
        teams_dict[team['name']] = team['id']
        # print(teams_dict)
        # print(all_teams_data_json)
    return teams_dict


# TODO: Добавить валидацию ввода name(?)
# Возвращает ID игрока по параметру web_name из elements
def return_player_id_by_name(name):
    data = all_players_data_json
    if data is None:
        prepare_data()
        data = all_players_data_json
    for player in data:
        if player['web_name'] == name:
            return player['id']
    print("Игрок с таким именем не найден")
    return None


# Возвращает исторические данные по игроку: расписание игр, статистику по проведенным играм, статистику по прошлым
# сезонам на вход принимается имя игрока(web_name из elements)

def return_players_historical_stats(name):
    player_id = return_player_id_by_name(name)
    if player_id:
        response = requests.get(players_data_url + str(player_id) + '/')
        data = response.json()
        return data
    else:
        return None


# Сохранение данных из общей выборки по FPL в DataFrame
def save_fpl_data_to_dataframes(frame_name):
    match frame_name:
        case "teams":
            data = return_fpl_data()
            df_teams = pd.DataFrame(data[frame_name])
            return df_teams
        case "elements":
            data = return_fpl_data()
            df_players = pd.DataFrame(data[frame_name])
            return df_players
        case "element_stats":
            data = return_fpl_data()
            df_players_stats_names = pd.DataFrame(data[frame_name])
            return df_players_stats_names
        case _:
            print('Указанные элементы не найдены')
            return None


# Сохранение исторических данных по конкретному игроку в DataFrame
def save_players_historical_data_to_dataframes(frame_name, player_name):
    match frame_name:
        case "fixtures":
            data = return_players_historical_stats(player_name)
            df_players_fixtures = pd.DataFrame(data[frame_name])
            # print(df_players_fixtures)
            return df_players_fixtures
        case "history":
            data = return_players_historical_stats(player_name)
            df_players_history = pd.DataFrame(data[frame_name])
            # print(df_players_history)
            return df_players_history
        case "history_past":
            data = return_players_historical_stats(player_name)
            df_players_history_past = pd.DataFrame(data[frame_name])
            # print(df_players_history_past)
            return df_players_history_past
        case _:
            print('Указанные элементы не найдены')
            return None


# Получает "очищенные" данные без лишних полей из общей выборки FPL. Сохраняет результат в DataFrame
def save_cleaned_fpl_data_to_dataframe(frame_name):
    df_full_data = save_fpl_data_to_dataframes(frame_name)
    match frame_name:
        case "teams":
            file_path = teams_useless_columns_csv_path
        case "elements":
            file_path = players_useless_columns_csv_path
        case "element_stats":
            file_path = players_stats_useless_columns_csv_path
        case "fixtures":
            file_path = fixtures_useless_columns_csv_path
        case "history":
            file_path = history_useless_columns_csv_path
        case "history_past":
            file_path = history_past_useless_columns_csv_path
        case _:
            print('Указанные элементы не найдены')
    df_useless_columns = pd.read_csv(file_path, header=None)
    useless_columns = df_useless_columns.iloc[:, 0].tolist()
    df_cleaned_data = df_full_data.drop(columns=[col for col in useless_columns if col in df_full_data.columns])
    # print(df_cleaned_data)
    return df_cleaned_data


# Получает "очищенные" исторические данные без лишних полей по игроку. Сохраняет результат в DataFrame
def save_cleaned_historical_data_to_dataframe(frame_name, player_name):
    df_full_data = save_players_historical_data_to_dataframes(frame_name, player_name)
    match frame_name:
        case "fixtures":
            file_path = fixtures_useless_columns_csv_path
        case "history":
            file_path = history_useless_columns_csv_path
        case "history_past":
            file_path = history_past_useless_columns_csv_path
        case _:
            print('Указанные элементы не найдены')
    df_useless_columns = pd.read_csv(file_path, header=None)
    useless_columns = df_useless_columns.iloc[:, 0].tolist()
    df_cleaned_data = df_full_data.drop(columns=[col for col in useless_columns if col in df_full_data.columns])
    # print(df_cleaned_data)
    return df_cleaned_data


# Сохраняет "очищенные" данные в формате CSV. Пока только FDL data
def save_data_to_csv(frame_name):
    data = save_cleaned_fpl_data_to_dataframe(frame_name)
    df_elements = pd.DataFrame(data)
    match frame_name:
        case "teams":
            df_elements.to_csv(os.path.join(data_dir, 'teams.csv'), index=False)
        case "elements":
            df_elements.to_csv(os.path.join(data_dir, 'players.csv'), index=False)
        case "element_stats":
            df_elements.to_csv(os.path.join(data_dir, 'stats_names.csv'), index=False)
        case _:
            print('Указанные элементы не найдены')


# Технический метод. Выводит все колонки DataFrame
def print_df_columns(frame_name):
    columns_list = save_fpl_data_to_dataframes(frame_name).columns.tolist()
    df_columns = pd.DataFrame(columns_list, columns=['Column Names'])
    print(df_columns)

# Выводит содержимое csv-файла. Просто в столбец без заголовков и индексов
def print_csv(df):
    # col = df.columns[0]
    # line = ", ".join(df[col].astype(str))
    # print(line)
    print(df.to_string(index=False, header=False))


def return_team_players_stats(team_name):
    global df_cleaned_players_data
    team_id = return_team_id_by_name(team_name)
    if team_id is None or team_id == "Команда не найдена":
        print("Команда не найдена")
        return None
    team_players_stats = df_cleaned_players_data[df_cleaned_players_data['team'] == team_id].copy()
    team_players_stats = transform_players_df_columns(team_players_stats)
    if team_players_stats.empty:
        print("Игроки данной команды не найдены")
        return None
    position_order = ['GKP', 'DEF', 'MID', 'FWD']
    team_players_stats['position'] = pd.Categorical(team_players_stats['position'], categories=position_order,
                                                    ordered=True)
    team_players_stats = team_players_stats.sort_values(by='position')
    # print(team_players_stats)
    return team_players_stats


# TODO: Придумать адаптацию длинных и непонятных имен полей на более короткие/понятные
def transform_players_df_columns(df):
    if df is None:
        prepare_data()
    transformed_data = change_position_value(df)
    transformed_data = change_team_id_for_name(transformed_data)
    # transformed_data = change_column_names_to_labels(transformed_data)
    return transformed_data

# Для параметров статистики игроков заменяет поле element_type значениями позиций игроков: GKP, DEF, MID, FWD
def change_position_value(df):
    all_players_stats = df.copy()
    position_map = {pos.value: pos.name for pos in Position}
    all_players_stats['position'] = all_players_stats['element_type'].map(position_map)
    all_players_stats.drop(columns=['element_type'], inplace=True)
    position_col = all_players_stats.pop('position')
    all_players_stats.insert(0, 'position', position_col)
    return all_players_stats

# Для параметров статистики игроков заменяет значение в поле team - вместо id подставляется название команды
def change_team_id_for_name(df):
    global teams_dict
    all_players_stats = df.copy()
    # строим обратный словарь: id -> имя
    id_to_name = {v: k for k, v in teams_dict.items()}
    # заменяем значения в колонке 'team'
    all_players_stats['team'] = all_players_stats['team'].map(id_to_name)
    return all_players_stats

# Метод, заменяющий значения из all_players_stats на полные названия полей из df_player_stats_names
def change_column_names_to_labels(df):
    all_players_stats = df.copy()
    for name in all_players_stats.columns:
        if name in df_player_stats_names['name'].values:
            label_value = df_player_stats_names.loc[df_player_stats_names['name'] == name, 'label'].values[0]
            all_players_stats.rename(columns={name: label_value}, inplace=True)
    return all_players_stats


# Подготовка данных перед первыми выборками
def prepare_data():
    global all_fpl_data_json
    global all_players_data_json
    global all_teams_data_json
    global player_stats_names_json
    global df_all_players_data
    global df_all_teams_data
    global df_player_stats_names
    global df_cleaned_players_data
    global df_cleaned_teams_data
    all_fpl_data_json = return_fpl_data()
    all_players_data_json = all_fpl_data_json['elements']
    all_teams_data_json = all_fpl_data_json['teams']
    player_stats_names_json = all_fpl_data_json['element_stats']
    df_all_players_data = pd.DataFrame(all_players_data_json)
    df_all_teams_data = pd.DataFrame(all_teams_data_json)
    df_player_stats_names = pd.DataFrame(player_stats_names_json)
    df_cleaned_players_data = save_cleaned_fpl_data_to_dataframe('elements')
    df_cleaned_teams_data = save_cleaned_fpl_data_to_dataframe('teams')
    return_all_teams_ids()


prepare_data()
# print(df_player_stats_names['label'])
# transform_players_df_columns()
# return_team_players_stats('Arsenal')
# return_all_teams_ids()
# print(teams_dict)