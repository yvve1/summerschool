import csv
import tkinter as tk
from tkinter import messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
from scipy.stats import norm
import math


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
        #elif a> threshold and abs(data[i][1] - data[i-1][1])<=1:
         #   peaks.append((t,a))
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


def count_measurements_per_minute(data):
    """
    Delar in data i 1-minutsperioder och räknar antalet mätningar per period.
    Returnerar: (minute_counts, minute_times)
    """
    if not data:
        return [], []
    
    min_time = data[0][0]
    max_time = data[-1][0]
    
    # Antal minuter
    num_minutes = math.ceil((max_time - min_time) / 60) + 1
    minute_counts = [0] * num_minutes
    
    # Räkna mätningar per minut
    for t, a in data:
        minute_index = int((t - min_time) / 60)
        if 0 <= minute_index < num_minutes:
            minute_counts[minute_index] += 1
    
    # Minut-etiketter (börjar från 0, 1, 2...)
    minute_times = list(range(len(minute_counts)))
    
    return minute_counts, minute_times


def calculate_normal_distribution(counts):
    """
    Beräknar parametrar för normalfördelning baserat på räkningar.
    """
    if not counts or sum(counts) == 0:
        return None, None
    
    counts = np.array(counts)
    mean = np.mean(counts)
    std = np.std(counts)
    
    if std == 0:
        std = 1
    
    return mean, std


# --- Inställningar ---
FILE1 = 'Amplitudes.csv'
FILE2 = 'amplitudes Mio.csv'
TIME_OFFSET = 0
TOLERANCE = 0.5
THRESHOLD = -45

# Läs data
data1 = read_csv(FILE1)
data2 = read_csv(FILE2)
peaks1 = find_peaks(data1, THRESHOLD)
peaks2 = find_peaks(data2, THRESHOLD)
simultaneous = find_simultaneous(peaks1, peaks2, TIME_OFFSET, TOLERANCE)

sim_times1 = [s[0] for s in simultaneous]
sim_times2 = [s[2] for s in simultaneous]

# Räkna mätningar per minut
counts1, minutes1 = count_measurements_per_minute(peaks1)
counts2, minutes2 = count_measurements_per_minute(data2)



# Beräkna normalfördelning
mean1, std1 = calculate_normal_distribution(counts1)
mean2, std2 = calculate_normal_distribution(counts2)

print(f'Fil 1: {len(peaks1)} toppar')
print(f'Fil 2: {len(peaks2)} toppar')
print(f'Samtidiga (offset={TIME_OFFSET}s, tolerans={TOLERANCE}s): {len(simultaneous)}')
print(f'\n--- Mätningar per minut ---')
print(f'Fil 1: Medel={mean1:.1f}, Std={std1:.1f}')
print(f'Fil 2: Medel={mean2:.1f}, Std={std2:.1f}')
print(f"Medelvärde: {mean1:.2f}")
print(f"Standardavvikelse: {std1:.2f}")
print(f"67%-intervall: {mean1-std1:.2f} - {mean1+std1:.2f}")
print(f"95-intervall: {mean1-2*std1:.2f} - {mean1+2*std1:.2f}")
print(f"99,7-intervall: {mean1-3*std1:.2f} - {mean1+3*std1:.2f}")
print(data1[:10])
# Lägg till denna debug-kod för att kontrollera:
print(f"Första 5 mätningar: {data1[:5]}")
print(f"Min tid: {data1[0][0]}s, Max tid: {data1[-1][0]}s")
print(f"Verklig varaktighet: {(data1[-1][0] - data1[0][0])/60:.1f} minuter")

data1 = read_csv(FILE1)
counts1, minutes1 = count_measurements_per_minute(data1)


print(f"TOTALT antal mätningar: {len(data1)}")
print(f"Antal minuter-buckets: {len(counts1)}")
print(f"Räkningar per minut: {counts1}")
print(f"Summa: {sum(counts1)}")
print(f"Medelvärde: {np.mean(counts1)}")

# --- Tkinter GUI ---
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
        t = min_t + i * (max_t - min_t) / 60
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
#    for t in sim_times:
#        closest = min(peaks, key=lambda p: abs(p[0] - t))
#        x, y = to_canvas(closest[0], closest[1])
#        canvas.create_oval(x - 7, y - 7, x + 7, y + 7, fill='green', outline='darkgreen', width=2)

    # Titel
    canvas.create_text(W // 2, 12, text=f'{label} — {len(peaks)} toppar, {len(sim_times)} samtidiga', font=('Arial', 11, 'bold'))
    canvas.create_oval(W - 180, 8, W - 170, 18, fill=color, outline=color)
    canvas.create_text(W - 165, 13, text='Topp', anchor='w', font=('Arial', 9))
    canvas.create_oval(W - 100, 6, W - 86, 20, fill='green', outline='darkgreen', width=2)
    canvas.create_text(W - 80, 13, text='Samtidig', anchor='w', font=('Arial', 9))


# --- Matplotlib-grafer för normalfördelning ---
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
fig.suptitle('Normalfördelning av mätningar per 1-minutsperiod', fontsize=14, fontweight='bold')

# Fil 1
axes[0].bar(minutes1, counts1, color='steelblue', alpha=0.7, edgecolor='black')
if mean1 and std1:
    x_range = np.linspace(0, len(minutes1), 100)
    # Normalisera normalfördelningen till samma skala som histogram
    normal_curve1 = norm.pdf(x_range, mean1, std1) * (len(minutes1) * np.mean(counts1))
    axes[0].plot(x_range, normal_curve1, 'r-', linewidth=2, label=f'Normal (μ={mean1:.1f}, σ={std1:.1f})')
    axes[0].legend()
axes[0].set_xlabel('Minut')
axes[0].set_ylabel('Antal mätningar')
axes[0].set_title('Fil 1 (Ivar)')
axes[0].grid(True, alpha=0.3)

# Fil 2
axes[1].bar(minutes2, counts2, color='tomato', alpha=0.7, edgecolor='black')
if mean2 and std2:
    x_range = np.linspace(0, len(minutes2), 100)
    # Normalisera normalfördelningen till samma skala som histogram
    normal_curve2 = norm.pdf(x_range, mean2, std2) * (len(minutes2) * np.mean(counts2))
    axes[1].plot(x_range, normal_curve2, 'darkred', linewidth=2, label=f'Normal (μ={mean2:.1f}, σ={std2:.1f})')
    axes[1].legend()
axes[1].set_xlabel('Minut')
axes[1].set_ylabel('Antal mätningar')
axes[1].set_title('Fil 2 (Mio)')
axes[1].grid(True, alpha=0.3)

plt.tight_layout()

# --- Tkinter-fönster ---
root = tk.Tk()
root.title(f'Decibelkurva — offset {TIME_OFFSET}s — {len(simultaneous)} samtidiga toppar')

canvas1 = tk.Canvas(root, width=W, height=H, bg='white')
canvas1.pack(padx=8, pady=4)
canvas2 = tk.Canvas(root, width=W, height=H, bg='white')
canvas2.pack(padx=8, pady=4)

tk.Label(root, text=f'Tidsdifferens: {TIME_OFFSET}s  |  Tolerans: {TOLERANCE}s  |  Fil1: {len(peaks1)} toppar  |  Fil2: {len(peaks2)} toppar  |  Samtidiga: {len(simultaneous)}',
         font=('Arial', 10), pady=6).pack()

draw(canvas1, data1, peaks1, sim_times1, 'steelblue', 'Fil 1')
#draw(canvas2, data2, peaks2, sim_times2, 'tomato', 'Fil 2')

# Lägg till knapp för att visa normalfördelningsgraferna
def show_distribution():
    plt.show()

btn_frame = tk.Frame(root)
btn_frame.pack(pady=10)
tk.Button(btn_frame, text='Visa normalfördelningsgrafar', command=show_distribution, font=('Arial', 10)).pack()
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
        row_count = 0
        for row in csv_reader:
            row_count += 1
            try:
                amplitude = parse_number(row['Sound pressure level (dB)'])
                current_time = parse_number(row['Time (s)'])
                data.append((current_time, amplitude))
                # Skriv ut första 10 rader för att inspektera
                if row_count <= 10:
                    print(f"Rad {row_count}: tid={current_time}, amp={amplitude}, raw={row}")
            except (KeyError, ValueError) as e:
                print(f"Fel på rad {row_count}: {e} — raw={row}")
                continue
        print(f"TOTALT rader i CSV: {row_count}")
        print(f"Rader som användes: {len(data)}")
    return data
read_csv(FILE1)

for interval in range(10, 310, 10):  # 10, 20, 30, ..., 300
    interval_counts = []
    results = []
    
    # Dela in tidsserien i buckets av denna storlek
    min_time = peaks1[0][0]
    max_time = peaks1[-1][0]
    
    num_intervals = int((max_time - min_time) / interval) + 1
    
    for i in range(num_intervals):
        start_time = min_time + i * interval
        end_time = start_time + interval
        
        # Räkna toppar inom denna range
        count = sum(1 for t, a in peaks1 if start_time <= t < end_time)
        interval_counts.append(count)
    
    # Beräkna standardavvikelse för denna intervall-storlek
    mean = np.mean(interval_counts)
    std = (np.std(interval_counts))/mean
    
    
    results.append((interval, mean, std))
    print(f"Intervall: {interval:3d}s | Medel: {mean:6.1f} toppar | Std: {std:6.2f}")

# Plotta resultaten
intervals = [r[0] for r in results]
stds = [r[2] for r in results]

plt.figure(figsize=(10, 5))
plt.plot(intervals, stds, 'o-', linewidth=2, markersize=8)
plt.xlabel('Tidsintervall (sekunder)')
plt.ylabel('Standardavvikelse (toppar)')
plt.title('Standardavvikelse vs tidsintervall')
plt.grid(True, alpha=0.3)
plt.show()
root.mainloop()

