import csv
import tkinter as tk
from datetime import datetime, timedelta
def timediff(time1, time2):
    start_time1 = None
    start_time2 = None
    
    with open(time1, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row['event'] == 'START':
                start_time1 = row['system time text']
                break
    
    with open(time2, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row['event'] == 'START':
                start_time2 = row['system time text']
                break
    
    if start_time1 and start_time2:
        # Parsa tidsstämplar (ta bort UTC-delen)
        time1_obj = datetime.strptime(start_time1.split(' UTC')[0], '%Y-%m-%d %H:%M:%S.%f')
        time2_obj = datetime.strptime(start_time2.split(' UTC')[0], '%Y-%m-%d %H:%M:%S.%f')
        
        # Beräkna skillnad
        diff = (time2_obj - time1_obj).total_seconds()
        
        return diff


    

    

def parse_number(value):
    if value is None:
        raise ValueError('Missing value')
    text = str(value).strip()
    if not text:
        raise ValueError('Empty value')
    text = text.replace('×10^', 'e').replace(',', '.')
    return float(text)


def read_csv(filename):
    with open(filename, 'r', encoding='utf-8', newline='') as file:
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
    return data


def find_peaks(data, threshold=-40):
    peaks = []
    for i in range(1, len(data) - 1):
        t, a = data[i]
        if a > threshold and a > data[i - 1][1] and a > data[i + 1][1]:
            peaks.append((t, a))
    return peaks


def find_simultaneous(peaks1, peaks2, time_offset, tolerance=0.01):
    adjusted2 = [(t - time_offset, a) for t, a in peaks2]
    simultaneous = []
    used2 = set()
    for t1, a1 in peaks1:
        for j, (t2, a2) in enumerate(adjusted2):
            if j in used2:
                continue
            if abs(t1 - t2) <= tolerance:
                simultaneous.append((t1, a1, peaks2[j][0], a2))
                used2.add(j)
                break
    return simultaneous


# --- Inställningar --
time1= "time Ivar.csv"
time2 = "time Mio.csv"
FILE1 = 'Amplitudes (1).csv'
FILE2 = 'Amplitudes (2).csv'
TOLERANCE = 0.5 #maximum amount off time between to peaks for a coincidence
THRESHOLD = -45 #taking out the bakground noice, would not recomend over -35db
TIME_OFFSET = timediff(time1, time2)
data1 = read_csv('amplitudes Ivar.csv')
data2 = read_csv('amplitudes Mio.csv')
peaks1 = find_peaks(data1, THRESHOLD)
peaks2 = find_peaks(data2, THRESHOLD)
simultaneous = find_simultaneous(peaks1, peaks2, TIME_OFFSET, TOLERANCE)

sim_times1 = [s[0] for s in simultaneous]
sim_times2 = [s[2] for s in simultaneous]

print(f'Fil 1: {len(peaks1)} toppar')
print(f'Fil 2: {len(peaks2)} toppar')
print(f'Samtidiga (offset={TIME_OFFSET}s, tolerans={TOLERANCE}s): {len(simultaneous)}')
for s in simultaneous:
    print(f'  Fil1 t={s[0]:.4f}s ({s[1]:.1f} dB)  <->  Fil2 t={s[2]:.4f}s ({s[3]:.1f} dB)')

# --- Rita med tkinter ---
W, H, PAD = 1200, 300, 60

all_times = [d[0] for d in data1] + [d[0] for d in data2]
all_amps = [d[1] for d in data1] + [d[1] for d in data2]
min_t, max_t = min(all_times), max(all_times)
min_a, max_a = min(all_amps), max(all_amps)


def to_canvas(t, a):
    x = PAD + (t - min_t) / (max_t - min_t) * (W - 2 * PAD)
    y = H - PAD - (a - min_a) / (max_a - min_a) * (H - 2 * PAD)
    return x, y


def draw(canvas, data, peaks, sim_times, color, label):
    canvas.delete('all')

    # -40 dB linje
    _, y40 = to_canvas(min_t, THRESHOLD)
    canvas.create_line(PAD, y40, W - PAD, y40, fill='gray', dash=(6, 4))
    canvas.create_text(PAD - 5, y40, text='-40 dB', anchor='e', fill='gray', font=('Arial', 8))

    # Axlar
    canvas.create_line(PAD, PAD, PAD, H - PAD, fill='black')
    canvas.create_line(PAD, H - PAD, W - PAD, H - PAD, fill='black')

    # Y-etiketter
    for db in range(int(min_a), int(max_a) + 1, 10):
        _, y = to_canvas(min_t, db)
        if PAD <= y <= H - PAD:
            canvas.create_line(PAD - 4, y, PAD, y, fill='black')
            canvas.create_text(PAD - 6, y, text=f'{db}', anchor='e', font=('Arial', 8))

    # X-etiketter
    for i in range(11):
        t = min_t + i * (max_t - min_t) / 10
        x, _ = to_canvas(t, min_a)
        canvas.create_line(x, H - PAD, x, H - PAD + 4, fill='black')
        canvas.create_text(x, H - PAD + 6, text=f'{t:.1f}s', anchor='n', font=('Arial', 8))

    # Kurva
    points = [to_canvas(t, a) for t, a in data]
    for i in range(len(points) - 1):
        canvas.create_line(points[i][0], points[i][1], points[i+1][0], points[i+1][1], fill=color, width=1)

    # Alla toppar
    for t, a in peaks:
        x, y = to_canvas(t, a)
        canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill=color, outline=color)

    # Samtidiga toppar
    for t in sim_times:
        closest = min(peaks, key=lambda p: abs(p[0] - t))
        x, y = to_canvas(closest[0], closest[1])
        canvas.create_oval(x - 7, y - 7, x + 7, y + 7, fill='green', outline='darkgreen', width=2)

    # Titel och förklaring
    canvas.create_text(W // 2, 12, text=f'{label} — {len(peaks)} toppar, {len(sim_times)} samtidiga', font=('Arial', 11, 'bold'))
    canvas.create_oval(W - 180, 8, W - 170, 18, fill=color, outline=color)
    canvas.create_text(W - 165, 13, text='Topp', anchor='w', font=('Arial', 9))
    canvas.create_oval(W - 100, 6, W - 86, 20, fill='green', outline='darkgreen', width=2)
    canvas.create_text(W - 80, 13, text='Samtidig', anchor='w', font=('Arial', 9))


root = tk.Tk()
root.title(f'Decibelkurva — offset {TIME_OFFSET}s — {len(simultaneous)} samtidiga toppar')

canvas1 = tk.Canvas(root, width=W, height=H, bg='white')
canvas1.pack(padx=8, pady=4)
canvas2 = tk.Canvas(root, width=W, height=H, bg='white')
canvas2.pack(padx=8, pady=4)

tk.Label(root, text=f'Tidsdifferens: {TIME_OFFSET}s  |  Tolerans: {TOLERANCE}s  |  Fil1: {len(peaks1)} toppar  |  Fil2: {len(peaks2)} toppar  |  Samtidiga: {len(simultaneous)}',
         font=('Arial', 10), pady=6).pack()

draw(canvas1, data1, peaks1, sim_times1, 'steelblue', 'Fil 1')
draw(canvas2, data2, peaks2, sim_times2, 'tomato', 'Fil 2')

root.mainloop()