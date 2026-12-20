from __future__ import annotations

import numpy as np


def make_hours() -> list[int]:

    return np.arange(0, 22, 3, dtype=int).tolist()


def vector_report(values: list[float]) -> dict:

    arr = np.asarray(values, dtype=float).copy()

    third = float(arr[2]) if arr.size > 2 else None
    last = float(arr[-1]) if arr.size > 0 else None

    return {
        "third": third,
        "last": last,
        "middle": arr[2:6].tolist(),
        "every_second": arr[::2].tolist(),
        "reversed": arr[::-1].tolist(),
    }


def change_vector(values: list[float]) -> list[float]:

    arr = np.asarray(values, dtype=float).copy()

    arr[2:5] = 99.0
    arr[::2] = -1.0

    return arr.tolist()


def cap_above(values: list[float], limit: float) -> list[float]:

    arr = np.asarray(values, dtype=float).copy()

    arr[arr > limit] = limit

    return arr.tolist()

def celsius_to_fahrenheit(values: list[float]) -> list[float]:
    arr = np.asarray(values, dtype=float)

    return (arr * 9 / 5 + 32).tolist()


if __name__ == "__main__":
    print("=== make_hours ===")
    print(make_hours())

    sample = [0, 3, 6, 9, 12, 15, 18, 21]

    print("\n=== vector_report ===")
    for key, val in vector_report(sample).items():
        print(f"  {key}: {val}")

    print("\n=== change_vector ===")
    print(change_vector(sample))

    print("\n=== cap_above (limit=25) ===")
    print(cap_above([12, 27, 19, 30, 22, 31], 25))

    print("\n=== celsius_to_fahrenheit ===")
    print(celsius_to_fahrenheit([0, 20, -40]))