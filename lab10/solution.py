import numpy as np

def make_table(rows: int, columns: int) -> list[list[int]]:
    table = np.arange(rows * columns).reshape(rows, columns)
    return table.tolist()


def rectangle(
    matrix: list[list[float]],
    row_start: int,
    row_stop: int,
    column_start: int,
    column_stop: int,
) -> list[list[float]]:
    arr = np.array(matrix)
    sub = arr[row_start:row_stop, column_start:column_stop]
    return sub.tolist()


def replace_rectangle(
    matrix: list[list[float]],
    row_start: int,
    row_stop: int,
    column_start: int,
    column_stop: int,
    value: float,
) -> list[list[float]]:
    arr = np.array(matrix).copy()
    arr[row_start:row_stop, column_start:column_stop] = value
    return arr.tolist()


def matrix_vector_product(
    matrix: list[list[float]], vector: list[float]
) -> list[float]:
    m = np.array(matrix)
    v = np.array(vector)
    result = m @ v
    return result.tolist()


def matrix_multiply(
    left: list[list[float]], right: list[list[float]]
) -> list[list[float]]:
    l_arr = np.array(left)
    r_arr = np.array(right)
    result = l_arr @ r_arr
    return result.tolist()


def transpose_matrix(matrix: list[list[float]]) -> list[list[float]]:
    arr = np.array(matrix)
    return arr.T.tolist()


def solve_system(
    matrix: list[list[float]], vector: list[float]
) -> list[float]:
    m = np.array(matrix)
    v = np.array(vector)
    x = np.linalg.solve(m, v)
    x_rounded = np.round(x, 6)
    return x_rounded.tolist()


def tensor_channel_mean(tensor: list) -> list:
    t = np.array(tensor)
    mean_val = t.mean(axis=-1)
    return mean_val.tolist()


def point_distance(first: list[float], second: list[float]) -> float:
    f = np.array(first)
    s = np.array(second)
    dist = np.linalg.norm(f - s)
    return round(float(dist), 6)



table = make_table(3, 4)
print("Таблица 3x4:", table)


sub = rectangle(table, 0, 2, 1, 3)
print("Срез [0:2, 1:3]:", sub)


modified = replace_rectangle(table, 1, 3, 0, 2, -1)
print("Копия с заменой:", modified)
print("Оригинал не изменён:", table[1][0] == 4)  # True


A = [[2, 1], [1, -1]]
b = [7, 1]
print("A @ b:", matrix_vector_product(A, b))  # [15, 6]

B = [[5, 6], [7, 8]]
print("A @ B:", matrix_multiply(A, B))


print("A^T:", transpose_matrix(A))



x = solve_system(A, b)
print("Решение A @ x = b:", x)

rgb_tensor = [[[10, 20, 30], [40, 50, 60]],
              [[70, 80, 90], [100, 110, 120]]]
print("Усреднение каналов:", tensor_channel_mean(rgb_tensor))
# [[20.0, 50.0], [80.0, 110.0]]

d = point_distance([0, 0], [3, 4])
print("Расстояние (0,0)-(3,4):", d)  # 5.0