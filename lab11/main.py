import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path


plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans', 'sans-serif']
plt.rcParams['axes.unicode_minus'] = False

charts = Path("charts")
charts.mkdir(exist_ok=True)


days = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
visitors = [42, 55, 61, 58, 76, 33, 18]

plt.figure(figsize=(10, 6))
plt.plot(days, visitors, marker='o', linestyle='-')
plt.title("Посещения библиотеки за неделю")
plt.xlabel("День недели")
plt.ylabel("Посетители, чел.")
plt.grid(True)
plt.tight_layout()
plt.savefig(charts / "01_library.png")
plt.close()


courses = ["Python", "Английский", "Дизайн", "Робототехника"]
students = [34, 21, 17, 28]

fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.bar(courses, students)
ax.bar_label(bars, padding=3)
ax.set_ylim(0, 40)
ax.set_title("Запись на факультативы")
ax.set_xlabel("Факультатив")
ax.set_ylabel("Студенты, чел.")
plt.tight_layout()
plt.savefig(charts / "02_courses.png")
plt.close()


travel_minutes = np.array([
    8, 10, 12, 12, 14, 15, 15, 16, 17, 18,
    18, 19, 20, 20, 21, 22, 23, 24, 25, 26,
    28, 30, 32, 35, 37, 40, 42, 45, 48, 52,
])

plt.figure(figsize=(10, 6))
plt.hist(travel_minutes, bins=6, edgecolor='black')
plt.title("Время на дорогу до университета")
plt.xlabel("Время, мин")
plt.ylabel("Число студентов")
plt.grid(axis='y')
plt.tight_layout()
plt.savefig(charts / "03_travel_time.png")
plt.close()


study_hours = [1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 6]
test_score = [42, 47, 51, 56, 58, 64, 67, 71, 74, 81]

plt.figure(figsize=(10, 6))
plt.scatter(study_hours, test_score, s=70, alpha=0.7)
plt.title("Подготовка и результат теста")
plt.xlabel("Подготовка, часы")
plt.ylabel("Баллы")
plt.tight_layout()
plt.savefig(charts / "04_study_score.png")
plt.close()

fig, axes = plt.subplots(1, 2, figsize=(12, 4))

axes[0].plot(days, visitors, marker='o', linestyle='-')
axes[0].set_title("Посещения библиотеки за неделю")
axes[0].set_xlabel("День недели")
axes[0].set_ylabel("Посетители, чел.")
axes[0].grid(True)

bars2 = axes[1].bar(courses, students)
axes[1].bar_label(bars2, padding=3)
axes[1].set_ylim(0, 40)
axes[1].set_title("Запись на факультативы")
axes[1].set_xlabel("Факультатив")
axes[1].set_ylabel("Студенты, чел.")

fig.suptitle("Данные студенческого кампуса", fontsize=14)
plt.tight_layout()
plt.savefig(charts / "05_two_panels.png")
plt.close()

print("Все графики успешно сохранены в папку charts/")