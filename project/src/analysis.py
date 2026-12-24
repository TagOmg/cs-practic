# Анализ партий из source.csv.
# Вопрос: как часто Магнус выигрывал проигранные позиции (камбэки) и насколько
# больше времени на ход он тратит в среднем в трезвом и не очень состоянии.
# Сравниваем два раза: белые против чёрных и трезвый против нетрезвого.
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from load_data import load_data

zagolovok, rows = load_data("../data/source.csv")

in_md = zagolovok.index('mode')
in_color = zagolovok.index('color')
in_res = zagolovok.index('result')
in_open = zagolovok.index('opening')
in_date = zagolovok.index('date')
in_turns = zagolovok.index('turns')
in_ams = zagolovok.index('avg_move_sec')
in_cw = zagolovok.index('comeback_win')

# Как в изначальном load_data: две группы по трезвости, а внутри каждой - цвета.
sober = {"mode": 'sober', 'n_white': 0, 'n_black': 0,
         'win_white': 0, 'win_black': 0,
         'cw_white': 0, 'cw_black': 0,
         'time_white': 0.0, 'time_black': 0.0}
drunk = {"mode": 'drunk', 'n_white': 0, 'n_black': 0,
         'win_white': 0, 'win_black': 0,
         'cw_white': 0, 'cw_black': 0,
         'time_white': 0.0, 'time_black': 0.0}
sc_sb = []
sc_dr = []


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


# Заполняем sober/drunk: партии, победы и камбэки отдельно по цветам.
def fill_groups(rows):
    for line in rows:
        if line[in_md] == 'sober':
            group = sober
            sc_sb.append(float(line[in_ams]))
        else:
            group = drunk
            sc_dr.append(float(line[in_ams]))
        color = line[in_color]
        group['n_' + color] = group['n_' + color] + 1
        group['time_' + color] = group['time_' + color] + float(line[in_ams])
        if line[in_res] == 'win':
            group['win_' + color] = group['win_' + color] + 1
        if line[in_cw] == 'True':
            group['cw_' + color] = group['cw_' + color] + 1


# Статистика группы по цвету (суммируем трезвый и нетрезвый).
def color_stats(group_a, group_b, color):
    n = group_a['n_' + color] + group_b['n_' + color]
    comebacks = group_a['cw_' + color] + group_b['cw_' + color]
    wins = group_a['win_' + color] + group_b['win_' + color]
    time_sum = group_a['time_' + color] + group_b['time_' + color]
    return {'n': n, 'comebacks': comebacks, 'wins': wins, 'time': time_sum / n}


# Статистика группы по трезвости (белые + чёрные).
def mode_stats(group):
    n = group['n_white'] + group['n_black']
    comebacks = group['cw_white'] + group['cw_black']
    wins = group['win_white'] + group['win_black']
    time_sum = group['time_white'] + group['time_black']
    return {'n': n, 'comebacks': comebacks, 'wins': wins, 'time': time_sum / n}


def share(part, whole):
    return 100.0 * part / whole


# ----- считаем числа -----
n_rows = count_rows(rows)
mean_sec = mean_column(rows, in_ams)
top_open, top_open_n = top_category(rows, in_open)
months = by_month(rows)
fill_groups(rows)

white = color_stats(sober, drunk, 'white')
black = color_stats(sober, drunk, 'black')
sb = mode_stats(sober)
dr = mode_stats(drunk)

white_cw = share(white['comebacks'], white['n'])
black_cw = share(black['comebacks'], black['n'])
white_win = share(white['wins'], white['n'])
black_win = share(black['wins'], black['n'])
sb_win = share(sb['wins'], sb['n'])
dr_win = share(dr['wins'], dr['n'])
sb_cw = share(sb['comebacks'], sb['n'])
dr_cw = share(dr['comebacks'], dr['n'])

diff_time = dr['time'] - sb['time']
diff_cw = white_cw - black_cw
all_cw = white['comebacks'] + black['comebacks']
all_cw_share = share(all_cw, white['n'] + black['n'])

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
print("[цвет] камбэки: белые", white['comebacks'], "| чёрные", black['comebacks'])
print("[цвет] процент побед: белые", round(white_win, 1), "| чёрные", round(black_win, 1))
print("[цвет] время на ход: белые", round(white['time'], 2), "| чёрные", round(black['time'], 2))
print("[трезвость] время на ход: трезвый", round(sb['time'], 2), "| нетрезвый", round(dr['time'], 2))
print("[трезвость] процент побед:", round(sb_win, 1), "|", round(dr_win, 1))
print("Разница времени на ход (нетрезвый - трезвый):", round(diff_time, 2), "сек")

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
out.append("")
out.append("-- сравнение белые / чёрные --")
out.append("Камбэки: белые " + str(white['comebacks']) + " из " + str(white['n'])
           + " (" + str(round(white_cw, 1)) + " %), чёрные " + str(black['comebacks'])
           + " из " + str(black['n']) + " (" + str(round(black_cw, 1)) + " %)")
out.append("Процент побед: белые " + str(round(white_win, 1)) + " %, чёрные "
           + str(round(black_win, 1)) + " %")
out.append("Среднее время на ход: белые " + str(round(white['time'], 2))
           + " сек, чёрные " + str(round(black['time'], 2)) + " сек")
out.append("Разница по камбэкам (белые - чёрные): " + str(round(diff_cw, 1)) + " %")
out.append("")
out.append("-- сравнение трезвый / нетрезвый --")
out.append("Процент побед: трезвый " + str(round(sb_win, 1)) + " %, нетрезвый "
           + str(round(dr_win, 1)) + " %")
out.append("Среднее время на ход: трезвый " + str(round(sb['time'], 2))
           + " сек, нетрезвый " + str(round(dr['time'], 2)) + " сек")
out.append("Камбэки: трезвый " + str(sb['comebacks']) + " из " + str(sb['n'])
           + " (" + str(round(sb_cw, 1)) + " %), нетрезвый " + str(dr['comebacks'])
           + " из " + str(dr['n']) + " (" + str(round(dr_cw, 1)) + " %)")
out.append("Разница времени на ход (нетрезвый - трезвый): " + str(round(diff_time, 2)) + " сек")
out.append("Доля камбэков от всех партий: " + str(round(all_cw_share, 1)) + " %")

with open("../results/answers.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(out) + "\n")

# ----- блок NumPy -----
numbers = []
for line in rows:
    numbers.append(float(line[in_ams]))
values = np.array(numbers)
print("values.shape:", values.shape)
print("mean, max:", values.mean(), values.max())
above_average = values[values > values.mean()]
print("выше среднего:", len(above_average))

pairs = []
for line in rows:
    pairs.append([float(line[in_turns]), float(line[in_ams])])
table = np.array(pairs)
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

# 2. столбцы - доля камбэков по четырём группам (цвет и трезвость)
group_names = ["трезвый/белые", "трезвый/чёрные", "нетрезвый/белые", "нетрезвый/чёрные"]
group_values = [share(sober['cw_white'], sober['n_white']),
                share(sober['cw_black'], sober['n_black']),
                share(drunk['cw_white'], drunk['n_white']),
                share(drunk['cw_black'], drunk['n_black'])]

fig, ax = plt.subplots()
ax.bar(group_names, group_values)
ax.set_ylim(0, max(group_values) * 1.2)
ax.set_title("Доля камбэков по группам")
ax.set_xlabel("Группа")
ax.set_ylabel("Камбэки, %")
plt.setp(ax.get_xticklabels(), rotation=20, ha='right')
fig.savefig("../charts/comeback_by_group.png", dpi=160, bbox_inches="tight")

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
