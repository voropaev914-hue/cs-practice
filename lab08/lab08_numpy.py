import numpy as np


hours = np.arange(0, 22, 3)
line = np.linspace(0, 1, 5)
zeros = np.zeros(6, dtype=int)
unknown_table = np.full((2, 3), -1)
identity = np.eye(3)

print("Задание 1")
print(hours)
print("shape:", hours.shape)
print("ndim:", hours.ndim)
print("size:", hours.size)
print("dtype:", hours.dtype)



print("\nЗадание 2")
print("Третий элемент:", hours[2])
print("Последний элемент:", hours[-1])
print("Элементы с индексами 2-5:", hours[2:6])
print("Каждый второй элемент:", hours[::2])
print("Массив в обратном порядке:", hours[::-1])



temperatures = np.array([
    [12, 14, 13, 15],
    [11, 13, 16, 17],
    [10, 12, 15, 18],
])

print("\nЗадание 3")
print("Форма:", temperatures.shape)
print("Число измерений:", temperatures.ndim)
print("Число элементов:", temperatures.size)
print("Вторая строка, третий столбец:", temperatures[1, 2])
print("Первая строка:")
print(temperatures[0])
print("Последний столбец:")
print(temperatures[:, -1])
print("Первые две строки без первого столбца:")
print(temperatures[:2, 1:])
print("Центральный фрагмент 2x2:")
print(temperatures[:2, 1:3])



matrix = np.arange(1, 26).reshape(5, 5)

print("\nЗадание 4")
first_three_rows = matrix[:3]
print(first_three_rows)
print("shape:", first_three_rows.shape)

last_two_rows = matrix[-2:]
print(last_two_rows)
print("shape:", last_two_rows.shape)

first_two_columns = matrix[:, :2]
print(first_two_columns)
print("shape:", first_two_columns.shape)

middle_block = matrix[1:4, 2:5]
print(middle_block)
print("shape:", middle_block.shape)

bottom_right_block = matrix[-2:, -2:]
print(bottom_right_block)
print("shape:", bottom_right_block.shape)



vector = np.array([10, 20, 30, 40, 50])
vector[1:4] = 0

small_matrix = np.arange(1, 10).reshape(3, 3)
small_matrix[0, :] = -1
small_matrix[1:, 1:] = 9

changed_hours = hours.copy()
changed_hours[2:5] = 99
changed_hours[::2] = -1

print("\nЗадание 5")
print("changed_hours:")
print(changed_hours)
print("Исходный hours:")
print(hours)


changed_matrix = matrix.copy()
changed_matrix[1, :] = 0
changed_matrix[:, -1] = -1
changed_matrix[1:4, 1:4] = 100

print("changed_matrix:")
print(changed_matrix)
print("Исходная matrix:")
print(matrix)



numbers = np.arange(12)
table = numbers.reshape(3, 4)
transposed = table.T

print("\nЗадание 6")
print("numbers shape:", numbers.shape)
print("table shape:", table.shape)
print("transposed shape:", transposed.shape)
