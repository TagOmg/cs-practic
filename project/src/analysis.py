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


def new_group(mode):
    # Как в изначальном load_data: накопители по цветам внутри группы.
    return {'mode': mode,
            'n_white': 0, 'n_black': 0,
            'win_white': 0, 'win_black': 0,
            'cw_white': 0, 'cw_black': 0,
            'time_white': 0.0, 'time_black': 0.0}


def count_rows(rows):
    return len(rows)


def mean_column(rows, index):
    total = 0.0
    for line in rows:
        total = total + float(line[index])
    return total / len(rows)


def top_category(rows, index):
    counts = {}
    for line in rows:
        counts[line[index]] = counts.get(line[index], 0) + 1
    top = ''
    top_n = 0
    for key in counts:
        if counts[key] > top_n:
            top_n, top = counts[key], key
    return top, top_n


def by_month(rows):
    months = {}
    for line in rows:
        month = line[in_date][:7]
        months[month] = months.get(month, 0) + 1
    return months


def total(groups, keys):
    # Складывает выбранные цвета у одной или нескольких групп.
    n = wins = comebacks = 0
    time_sum = 0.0
    for group in groups:
        for key in keys:
            n += group['n_' + key]
            wins += group['win_' + key]
            comebacks += group['cw_' + key]
            time_sum += group['time_' + key]
    return {'n': n, 'wins': wins, 'comebacks': comebacks, 'time': time_sum / n}


def share(part, whole):
    return 100.0 * part / whole


# Заполняем sober/drunk по строкам файла.
sober = new_group('sober')
drunk = new_group('drunk')
for line in rows:
    group = sober if line[in_md] == 'sober' else drunk
    color = line[in_color]
    group['n_' + color] += 1
    group['time_' + color] += float(line[in_ams])
    if line[in_res] == 'win':
        group['win_' + color] += 1
    if line[in_cw] == 'True':
        group['cw_' + color] += 1

white = total([sober, drunk], ['white'])
black = total([sober, drunk], ['black'])
sb = total([sober], ['white', 'black'])
dr = total([drunk], ['white', 'black'])

months = by_month(rows)
month_names = sorted(months)

# ----- числа из задания -----
n_rows = count_rows(rows)
mean_sec = mean_column(rows, in_ams)
top_open, top_open_n = top_category(rows, in_open)

# ----- блок NumPy -----
values = np.array([float(line[in_ams]) for line in rows])
table = np.array([[float(line[in_turns]), float(line[in_ams])] for line in rows])

# ----- собираем ответы один раз -----
out = []
out.append(f"Строк в файле: {n_rows}")
out.append(f"Среднее время на ход: {round(mean_sec, 2)} сек")
out.append(f"Самое частое открытие: {top_open} ({top_open_n} партий)")
out.append("Партий по месяцам: " + ", ".join(f"{m}={months[m]}" for m in month_names))
out.append("")
out.append("-- сравнение белые / чёрные --")
out.append(f"Камбэки: белые {white['comebacks']} из {white['n']} ({round(share(white['comebacks'], white['n']), 1)} %), "
           f"чёрные {black['comebacks']} из {black['n']} ({round(share(black['comebacks'], black['n']), 1)} %)")
out.append(f"Процент побед: белые {round(share(white['wins'], white['n']), 1)} %, "
           f"чёрные {round(share(black['wins'], black['n']), 1)} %")
out.append(f"Среднее время на ход: белые {round(white['time'], 2)} сек, чёрные {round(black['time'], 2)} сек")
out.append("")
out.append("-- сравнение трезвый / нетрезвый --")
out.append(f"Процент побед: трезвый {round(share(sb['wins'], sb['n']), 1)} %, "
           f"нетрезвый {round(share(dr['wins'], dr['n']), 1)} %")
out.append(f"Среднее время на ход: трезвый {round(sb['time'], 2)} сек, нетрезвый {round(dr['time'], 2)} сек")
out.append(f"Камбэки: трезвый {sb['comebacks']} из {sb['n']} ({round(share(sb['comebacks'], sb['n']), 1)} %), "
           f"нетрезвый {dr['comebacks']} из {dr['n']} ({round(share(dr['comebacks'], dr['n']), 1)} %)")
out.append(f"Разница времени на ход (нетрезвый - трезвый): {round(dr['time'] - sb['time'], 2)} сек")
out.append(f"Доля камбэков от всех партий: {round(share(white['comebacks'] + black['comebacks'], n_rows), 1)} %")
out.append("")
out.append("-- NumPy --")
out.append(f"values.shape: {values.shape}")
out.append(f"mean, max: {round(values.mean(), 2)}, {values.max()}")
out.append(f"выше среднего: {len(values[values > values.mean()])}")
out.append(f"table.shape: {table.shape}")
out.append(f"table[:3, :2]: {(table[:3, :2]).tolist()}")

for line in out:
    print(line)
with open("../results/answers.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(out) + "\n")

# ----- графики Matplotlib -----
def save(fig, name):
    fig.savefig("../charts/" + name, dpi=160, bbox_inches="tight")


# 1. линия - число партий по месяцам
fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(month_names, [months[m] for m in month_names], marker='o')
ax.set_title("Число партий по месяцам")
ax.set_xlabel("Месяц")
ax.set_ylabel("Партий")
plt.setp(ax.get_xticklabels(), rotation=90)
save(fig, "by_month.png")

# 2. столбцы - доля камбэков по группам (цвет и трезвость)
names = ["трезвый/белые", "трезвый/чёрные", "нетрезвый/белые", "нетрезвый/чёрные"]
vals = [share(sober['cw_white'], sober['n_white']), share(sober['cw_black'], sober['n_black']),
        share(drunk['cw_white'], drunk['n_white']), share(drunk['cw_black'], drunk['n_black'])]
fig, ax = plt.subplots()
ax.bar(names, vals)
ax.set_ylim(0, max(vals) * 1.2)
ax.set_title("Доля камбэков по группам")
ax.set_xlabel("Группа")
ax.set_ylabel("Камбэки, %")
plt.setp(ax.get_xticklabels(), rotation=20, ha='right')
save(fig, "comeback_by_group.png")

# 3. гистограмма - распределение времени на ход
fig, ax = plt.subplots()
ax.hist(values, bins=30)
ax.set_title("Распределение среднего времени на ход")
ax.set_xlabel("Среднее время на ход, сек")
ax.set_ylabel("Партий")
save(fig, "time_hist.png")

# 4. точки - длина партии и время на ход
fig, ax = plt.subplots()
ax.scatter(table[:, 0], table[:, 1], s=6)
ax.set_title("Длина партии и среднее время на ход")
ax.set_xlabel("Ходов в партии")
ax.set_ylabel("Среднее время на ход, сек")
save(fig, "turns_time_scatter.png")

print("Готово: answers.txt и 4 графика сохранены")
