# Удаление значений из листа
# my_list = [1, 2, 3, 4, 5]
# values_to_exclude = [2, 4]
# filtered_list = [x for x in my_list if x not in values_to_exclude]
# print(filtered_list)  # [1, 3, 5]

# Публикация листа в несколько колонок
# import pandas as pd
# import math
#
# # Исходный список
# my_list = [1, 2, 3, 4, 5, 6, 7, 8, 9]
#
# # Количество столбцов
# num_cols = 3
#
# # Вычисляем количество строк, округляем вверх
# num_rows = math.ceil(len(my_list) / num_cols)
#
# # Разбиваем список на список списков по num_cols
# list_of_lists = [my_list[i*num_rows:(i+1)*num_rows] for i in range(num_cols)]
#
# # Транспонируем список, чтобы получить строки
# rows = list(zip(*list_of_lists))
#
# # Создаём DataFrame
# df = pd.DataFrame(rows, columns=[f'Col{i+1}' for i in range(num_cols)])
#
# print(df)

