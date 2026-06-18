import csv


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

    # Läs in all data först
    data = []
    for row in csv_reader:
        try:
            amplitude = parse_number(row['Sound pressure level (dB)'])
            current_time = parse_number(row['Time (s)'])
            data.append((current_time, amplitude))
        except (KeyError, ValueError):
            continue

# Hitta lokala maxvärden över -40 dB
peaks = []
for i in range(1, len(data) - 1):
    time_prev, amp_prev = data[i - 1]
    time_curr, amp_curr = data[i]
    time_next, amp_next = data[i + 1]

    if amp_curr > -40 and amp_curr > amp_prev and amp_curr > amp_next:
        peaks.append((time_curr, amp_curr))
        print(f'Topp vid t={time_curr:.6f}s: {amp_curr:.2f} dB')

print(f'\nAntal toppar: {len(peaks)}')