# Анализ партий из source.csv: считаем числа из задания, делаем блок NumPy
# и рисуем четыре графика в папку charts/, ответы пишем в results/answers.txt.
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from load_data import load_data

zagolovok, rows = load_data("../data/source.csv")

in_md = zagolovok.index('mode')
in_date = zagolovok.index('date')
in_color = zagolovok.index('color')
in_res = zagolovok.index('result')
in_speed = zagolovok.index('speed')
in_open = zagolovok.index('opening')
in_turns = zagolovok.index('turns')
in_ams = zagolovok.index('avg_move_sec')
in_cw = zagolovok.index('comeback_win')


# 1. сколько строк прочитано
def count_rows(rows):
    return len(rows)


# 2. среднее одного числового столбца (время на ход)
def mean_column(rows, index):
    total = 0.0
    for line in rows:
        total = total + float(line[index])
    return total / len(rows)


# 3. категория с самым большим значением (открытие, которое встречалось чаще всего)
def top_category(rows, index):
    counts = {}
    for line in rows:
        key = line[index]
        counts[key] = counts.get(key, 0) + 1
    top = ''
    top_n = 0
    for key in counts:
        if counts[key] > top_n:
            top_n = counts[key]
            top = key
    return top, top_n


# 4. значения по порядку из файла (число партий по месяцам)
def by_month(rows):
    months = {}
    for line in rows:
        month = line[in_date][:7]
        months[month] = months.get(month, 0) + 1
    return months


# 5. сравнение двух групп (трезвый и нетрезвый аккаунты)
def compare_groups(rows):
    sober = {'mode': 'sober', 'n': 0, 'time_sum': 0.0, 'wins': 0, 'comebacks': 0}
    drunk = {'mode': 'drunk', 'n': 0, 'time_sum': 0.0, 'wins': 0, 'comebacks': 0}
    for line in rows:
        if line[in_md] == 'sober':
            group = sober
        else:
            group = drunk
        group['n'] = group['n'] + 1
        group['time_sum'] = group['time_sum'] + float(line[in_ams])
        if line[in_res] == 'win':
            group['wins'] = group['wins'] + 1
        if line[in_cw] == 'True':
            group['comebacks'] = group['comebacks'] + 1
    return sober, drunk


def avg_time(group):
    return group['time_sum'] / group['n']


def share(part, whole):
    return 100.0 * part / whole


# ----- считаем числа -----
n_rows = count_rows(rows)
mean_sec = mean_column(rows, in_ams)
top_open, top_open_n = top_category(rows, in_open)
months = by_month(rows)
sober, drunk = compare_groups(rows)

sb_avg = avg_time(sober)
dr_avg = avg_time(drunk)
sb_win = share(sober['wins'], sober['n'])
dr_win = share(drunk['wins'], drunk['n'])
sb_cw = share(sober['comebacks'], sober['n'])
dr_cw = share(drunk['comebacks'], drunk['n'])
diff_sec = dr_avg - sb_avg
all_cw = sober['comebacks'] + drunk['comebacks']
all_cw_share = share(all_cw, n_rows)

best_month = ''
best_month_n = 0
month_names = list(months.keys())
month_names.sort()
for month in months:
    if months[month] > best_month_n:
        best_month_n = months[month]
        best_month = month

# ----- печатаем -----
print("Строк в файле:", n_rows)
print("Среднее время на ход:", round(mean_sec, 2), "сек")
print("Самое частое открытие:", top_open, "(", top_open_n, "партий )")
print("Больше всего партий в месяце:", best_month, "(", best_month_n, ")")
print("Время на ход, трезвый:", round(sb_avg, 2), "сек | процент побед:", round(sb_win, 1))
print("Время на ход, нетрезвый:", round(dr_avg, 2), "сек | процент побед:", round(dr_win, 1))
print("Камбэков (трезвый):", sober['comebacks'], "| (нетрезвый):", drunk['comebacks'])
print("Разница времени на ход (нетрезвый - трезвый):", round(diff_sec, 2), "сек")

# ----- пишем answers.txt -----
out = []
out.append("Строк в файле: " + str(n_rows))
out.append("Среднее время на ход: " + str(round(mean_sec, 2)) + " сек")
out.append("Самое частое открытие: " + top_open + " (" + str(top_open_n) + " партий)")
out.append("Больше всего партий в месяце: " + best_month + " (" + str(best_month_n) + ")")
month_line = []
for month in month_names:
    month_line.append(month + "=" + str(months[month]))
out.append("Партий по месяцам: " + ", ".join(month_line))
out.append("Среднее время на ход (трезвый): " + str(round(sb_avg, 2)) + " сек")
out.append("Среднее время на ход (нетрезвый): " + str(round(dr_avg, 2)) + " сек")
out.append("Процент побед (трезвый): " + str(round(sb_win, 1)) + " %")
out.append("Процент побед (нетрезвый): " + str(round(dr_win, 1)) + " %")
out.append("Камбэки - трезвый: " + str(sober['comebacks']) + " из " + str(sober['n'])
           + " (" + str(round(sb_cw, 1)) + " %)")
out.append("Камбэки - нетрезвый: " + str(drunk['comebacks']) + " из " + str(drunk['n'])
           + " (" + str(round(dr_cw, 1)) + " %)")
out.append("Доля камбэков от всех партий: " + str(round(all_cw_share, 1)) + " %")
out.append("Разница времени на ход (нетрезвый - трезвый): " + str(round(diff_sec, 2)) + " сек")

with open("../results/answers.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(out) + "\n")

# ----- блок NumPy -----
values = np.array([float(line[in_ams]) for line in rows])
print("values.shape:", values.shape)
print("mean, max:", values.mean(), values.max())
above_average = values[values > values.mean()]
print("выше среднего:", len(above_average))

table = np.array([[float(line[in_turns]), float(line[in_ams])] for line in rows])
print("table.shape:", table.shape)
print("table[:3, :2]:")
print(table[:3, :2])

# ----- графики Matplotlib -----
# 1. линия - число партий по месяцам
month_values = []
for month in month_names:
    month_values.append(months[month])

fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(month_names, month_values, marker='o')
ax.set_title("Число партий по месяцам")
ax.set_xlabel("Месяц")
ax.set_ylabel("Партий")
plt.setp(ax.get_xticklabels(), rotation=90)
fig.savefig("../charts/by_month.png", dpi=160, bbox_inches="tight")

# 2. столбцы - число партий по контролю времени (категории)
speed_counts = {}
for line in rows:
    speed_counts[line[in_speed]] = speed_counts.get(line[in_speed], 0) + 1
speed_names = list(speed_counts.keys())
speed_values = []
for name in speed_names:
    speed_values.append(speed_counts[name])

fig, ax = plt.subplots()
ax.bar(speed_names, speed_values)
ax.set_ylim(0, max(speed_values) * 1.1)
ax.set_title("Число партий по контролю времени")
ax.set_xlabel("Контроль времени")
ax.set_ylabel("Партий")
fig.savefig("../charts/by_speed.png", dpi=160, bbox_inches="tight")

# 3. гистограмма - распределение времени на ход
fig, ax = plt.subplots()
ax.hist(values, bins=30)
ax.set_title("Распределение среднего времени на ход")
ax.set_xlabel("Среднее время на ход, сек")
ax.set_ylabel("Партий")
fig.savefig("../charts/time_hist.png", dpi=160, bbox_inches="tight")

# 4. точки - длина партии и время на ход
fig, ax = plt.subplots()
ax.scatter(table[:, 0], table[:, 1], s=6)
ax.set_title("Длина партии и среднее время на ход")
ax.set_xlabel("Ходов в партии")
ax.set_ylabel("Среднее время на ход, сек")
fig.savefig("../charts/turns_time_scatter.png", dpi=160, bbox_inches="tight")

print("Готово: answers.txt и 4 графика сохранены")
