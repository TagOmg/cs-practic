# Тема: список шахматных партий Магнуса Карлсена.
# Два аккаунта: DrNykterstein (трезвый) и DrDrunkenstein (нетрезвый).
# Вопрос: как часто Магнус выигрывал проигранные позиции (камбэки) и насколько
# больше времени на ход он тратит в среднем в трезвом и не очень состоянии.
import csv


def load_data(path="../data/source.csv"):
    # Читаем заголовок и все строки файла.
    with open(path, 'r', encoding='utf-8') as lines:
        zagolovok = lines.readline().strip().split(',')
        rows = []
        for line in csv.reader(lines):
            if line:
                rows.append(line)
    return zagolovok, rows
