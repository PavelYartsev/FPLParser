import requests

from Common import fpl_url


# Возвращает общую информацию
# Схема данных:
# chips
# events
# game_settings
# game_config
# phases
# teams
# total_players
# elements
# element_stats
# element_types
def return_fpl_data():
    response = requests.get(fpl_url)
    if response.status_code == 200:
        data = response.json()
        return data
    else:
        print("Ошибка загрузки данных")
        return []
