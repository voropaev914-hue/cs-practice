
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from load_data import load_rows

PROJECT_DIR = Path(__file__).resolve().parents[1]
CHARTS_DIR = PROJECT_DIR / "charts"
RESULTS_PATH = PROJECT_DIR / "results" / "answers.txt"

MONTH_NAMES = [
    "январь", "февраль", "март", "апрель", "май", "июнь",
    "июль", "август", "сентябрь", "октябрь", "ноябрь", "декабрь",
]


def add_revenue(rows):
    for row in rows:
        row["revenue"] = row["price"] * row["quantity"]
    return rows


def total(rows, field):
    return sum(row[field] for row in rows)


def average(rows, field):
    return total(rows, field) / len(rows)


def sum_by(rows, key_field, value_field):
    sums = defaultdict(float)
    for row in rows:
        sums[row[key_field]] += row[value_field]
    return dict(sums)


def revenue_by_month(rows):
    result = {name: 0.0 for name in MONTH_NAMES}
    for row in rows:
        result[MONTH_NAMES[row["date"].month - 1]] += row["revenue"]
    return result


def compare_cities(rows):
    by_city = sum_by(rows, "city", "revenue")
    return by_city.get("Москва", 0.0), by_city.get("Санкт-Петербург", 0.0)




def format_number(value, digits=0):
    return f"{value:,.{digits}f}".replace(",", " ").replace(".", ",")


def format_money(value):
    return f"{format_number(value)} руб."


def format_percent(value):
    return format_number(value * 100, 1) + "%"




def numpy_block(rows):

    values = np.array([row["revenue"] for row in rows])
    print(values.shape)
    print(values.mean(), values.max())

    above_average = values[values > values.mean()]
    print(len(above_average))

    table = np.array([[row["price"], row["quantity"]] for row in rows])
    print(table.shape)
    print(table[:3, :2])

    return {
        "values_shape": values.shape,
        "mean": float(values.mean()),
        "max": float(values.max()),
        "above_average": int(len(above_average)),
        "table_shape": table.shape,
        "table_head": table[:3, :2],
    }



def analyze(rows):

    rows = add_revenue(rows)

    by_category = sum_by(rows, "category", "revenue")
    by_month = revenue_by_month(rows)
    moscow, spb = compare_cities(rows)
    total_revenue = total(rows, "revenue")
    top_category = max(by_category, key=by_category.get)

    return {
        "n_rows": len(rows),
        "total_revenue": total_revenue,
        "avg_check": average(rows, "revenue"),
        "by_category": by_category,
        "top_category": top_category,
        "top_share": by_category[top_category] / total_revenue,
        "by_month": by_month,
        "best_month": max(by_month, key=by_month.get),
        "moscow": moscow,
        "spb": spb,
        "avg_price": average(rows, "price"),
        "avg_quantity": average(rows, "quantity"),
        "numpy": numpy_block(rows),
    }


def make_lines(result):
    np_results = result["numpy"]

    lines = [
        f"Строк в файле: {result['n_rows']}",
        f"Общая выручка: {format_money(result['total_revenue'])}",
        f"Средний чек: {format_money(result['avg_check'])}",
        f"Самая доходная категория: {result['top_category']}",
        "",
        "Выручка по месяцам:",
    ]
    for month, value in result["by_month"].items():
        lines.append(f"  {month.capitalize()}: {format_money(value)}")
    lines.append(f"  самый прибыльный месяц — {result['best_month']}")
    lines.append("")

    lines.append("Сравнение городов:")
    cities_total = result["moscow"] + result["spb"]
    lines.append(
        f"  Москва: {format_money(result['moscow'])} "
        f"({format_percent(result['moscow'] / cities_total)})"
    )
    lines.append(
        f"  Санкт-Петербург: {format_money(result['spb'])} "
        f"({format_percent(result['spb'] / cities_total)})"
    )
    difference = abs(result["moscow"] - result["spb"])
    if result["moscow"] >= result["spb"]:
        lines.append(f"  Москва продала на {format_money(difference)} больше")
    else:
        lines.append(f"  Санкт-Петербург продал на {format_money(difference)} больше")
    lines.append("")

    lines.append("Ещё посчитано (таких чисел нет в CSV в готовом виде):")
    lines.append(f"  Средняя цена товара: {format_money(result['avg_price'])}")
    lines.append(
        f"  Среднее количество товаров в заказе: {format_number(result['avg_quantity'], 1)} шт."
    )
    lines.append(
        f"  Доля категории «{result['top_category']}» в выручке: "
        f"{format_percent(result['top_share'])}"
    )
    lines.append("")

    lines.append("NumPy:")
    lines.append(f"  values.shape = {np_results['values_shape']}")
    lines.append(f"  Средняя выручка за заказ: {format_money(np_results['mean'])}")
    lines.append(f"  Максимальная выручка за заказ: {format_money(np_results['max'])}")
    lines.append(f"  Заказов с выручкой выше среднего: {np_results['above_average']}")
    lines.append(f"  table.shape = {np_results['table_shape']}")
    lines.append("  Первые три строки таблицы «цена, количество»:")
    for price, quantity in np_results["table_head"]:
        lines.append(f"    цена {price:.0f} руб. × {quantity:.0f} шт.")
    return lines


def build_charts(rows, result):
    """Строит четыре графика и сохраняет их в charts/."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    months = list(result["by_month"])
    ax.plot(
        months,
        [result["by_month"][month] for month in months],
        marker="o",
        color="#4C72B0",
    )
    ax.set_title("Выручка по месяцам")
    ax.set_xlabel("Месяц")
    ax.set_ylabel("Выручка, руб.")
    ax.tick_params(axis="x", rotation=45)
    ax.grid(alpha=0.3)
    fig.savefig(CHARTS_DIR / "revenue_by_month.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    categories = sorted(result["by_category"], key=result["by_category"].get, reverse=True)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(
        categories,
        [result["by_category"][category] for category in categories],
        color="#55A868",
    )
    ax.set_title("Выручка по категориям")
    ax.set_xlabel("Категория")
    ax.set_ylabel("Выручка, руб.")
    ax.set_ylim(bottom=0)  # ось с числами начинается с нуля
    ax.grid(axis="y", alpha=0.3)
    fig.savefig(CHARTS_DIR / "revenue_by_category.png", dpi=160, bbox_inches="tight")
    plt.close(fig)
    revenues = [row["revenue"] for row in rows]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.hist(revenues, bins=20, color="#C44E52", edgecolor="white")
    ax.set_title("Распределение выручки за заказ")
    ax.set_xlabel("Выручка, руб.")
    ax.set_ylabel("Количество заказов")
    ax.set_ylim(bottom=0)
    ax.grid(axis="y", alpha=0.3)
    fig.savefig(CHARTS_DIR / "revenue_histogram.png", dpi=160, bbox_inches="tight")
    plt.close(fig)
    prices = [row["price"] for row in rows]
    quantities = [row["quantity"] for row in rows]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.scatter(prices, quantities, alpha=0.7, color="#8172B2")
    ax.set_title("Цена и количество товара в заказе")
    ax.set_xlabel("Цена, руб.")
    ax.set_ylabel("Количество, шт.")
    ax.grid(alpha=0.3)
    fig.savefig(CHARTS_DIR / "price_quantity_scatter.png", dpi=160, bbox_inches="tight")
    plt.close(fig)



def main():

    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass

    rows = add_revenue(load_rows())
    result = analyze(rows)

    lines = make_lines(result)
    report = "\n".join(lines)
    print(report)

    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_PATH.write_text(report + "\n", encoding="utf-8")

    build_charts(rows, result)
    print("\nГрафики сохранены в папку charts/, ответы — в results/answers.txt")


if __name__ == "__main__":
    main()
