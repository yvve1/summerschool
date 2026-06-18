import csv
import tkinter as tk


def parse_number(value):
    if value is None:
        raise ValueError('Missing value')
    text = str(value).strip()
    if not text:
        raise ValueError('Empty value')
    text = text.replace('×10^', 'e').replace(',', '.')
    return float(text)


with open('Amplitudes (2).csv', 'r', encoding='utf-8', newline='') as file:
    sample = file.read(4096)
    file.seek(0)
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=',;')
    except csv.Error:
        dialect = csv.get_dialect('excel')

    csv_reader = csv.DictReader(file, dialect=dialect)
    data = []
    for row in csv_reader:
        try:
            amplitude = parse_number(row['Sound pressure level (dB)'])
            current_time = parse_number(row['Time (s)'])
            data.append((current_time, amplitude))
        except (KeyError, ValueError):
            continue

THRESHOLD = -50             #might not be the optimal value based on the generall loudness in the room (db)

peaks = []

for i in range(1, len(data) - 1):
    t, a = data[i]
    if a > THRESHOLD and a > data[i - 1][1] and a > data[i + 1][1]:
        peaks.append((t, a))
        break


for t, a in peaks:
    print(f'Topp vid t={t:.6f}s: {a:.2f} dB')
print(f'\nAntal toppar: {len(peaks)}')

W, H = 1200, 500
PAD = 60

times = [d[0] for d in data]
amplitudes = [d[1] for d in data]

min_t, max_t = min(times), max(times)
min_a, max_a = min(amplitudes), max(amplitudes)

def to_canvas(t, a):
    x = PAD + (t - min_t) / (max_t - min_t) * (W - 2 * PAD)
    y = H - PAD - (a - min_a) / (max_a - min_a) * (H - 2 * PAD)
    return x, y

root = tk.Tk()
root.title('Decibelkurva med toppar')
canvas = tk.Canvas(root, width=W, height=H, bg='white')
canvas.pack()

_, y40 = to_canvas(min_t, THRESHOLD)
canvas.create_line(PAD, y40, W - PAD, y40, fill='gray', dash=(6, 4))
canvas.create_text(PAD - 5, y40, text=f'{THRESHOLD} dB', anchor='e', fill='gray', font=('Arial', 8))

canvas.create_line(PAD, PAD, PAD, H - PAD, fill='black')
canvas.create_line(PAD, H - PAD, W - PAD, H - PAD, fill='black')

for db in range(int(min_a), int(max_a) + 1, 10):
    _, y = to_canvas(min_t, db)
    if PAD <= y <= H - PAD:
        canvas.create_line(PAD - 4, y, PAD, y, fill='black')
        canvas.create_text(PAD - 6, y, text=f'{db}', anchor='e', font=('Arial', 8))

steps = 10
for i in range(steps + 1):
    t = min_t + i * (max_t - min_t) / steps
    x, _ = to_canvas(t, min_a)
    canvas.create_line(x, H - PAD, x, H - PAD + 4, fill='black')
    canvas.create_text(x, H - PAD + 6, text=f'{t:.1f}s', anchor='n', font=('Arial', 8))

points = [to_canvas(t, a) for t, a in zip(times, amplitudes)]
for i in range(len(points) - 1):
    x1, y1 = points[i]
    x2, y2 = points[i + 1]
    canvas.create_line(x1, y1, x2, y2, fill='steelblue', width=1)

for t, a in peaks:
    x, y = to_canvas(t, a)
    canvas.create_oval(x - 4, y - 4, x + 4, y + 4, fill='red', outline='red')

canvas.create_text(W // 2, H - 10, text='Tid (s)', font=('Arial', 10))
canvas.create_text(12, H // 2, text='dB', font=('Arial', 10), angle=90)
canvas.create_text(W // 2, 15, text=f'Decibelkurva — {len(peaks)} toppar', font=('Arial', 12, 'bold'))

root.mainloop()