import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Read the CSV file
csv_data = pd.read_csv('LOG_R001.csv')

from io import StringIO
df = pd.read_csv(StringIO(csv_data))

# Create figure with subplots
fig, axes = plt.subplots(2, 3, figsize=(15, 10))
fig.suptitle('Muon Detector Data Analysis', fontsize=16, fontweight='bold')

# Plot 1: Event number vs Timestamp
axes[0, 0].plot(df['Event number'], df['Timestamp [ms]'], marker='o', color='blue', linewidth=2)
axes[0, 0].set_xlabel('Event Number')
axes[0, 0].set_ylabel('Timestamp [ms]')
axes[0, 0].set_title('Timestamp vs Event')
axes[0, 0].grid(True, alpha=0.3)

# Plot 2: ADC values
axes[0, 1].bar(df['Event number'], df['ADC [0-1023]'], color='green', alpha=0.7)
axes[0, 1].set_xlabel('Event Number')
axes[0, 1].set_ylabel('ADC [0-1023]')
axes[0, 1].set_title('ADC Values')
axes[0, 1].grid(True, alpha=0.3, axis='y')

# Plot 3: SiPM voltage
axes[0, 2].bar(df['Event number'], df['SiPM [mV]'], color='red', alpha=0.7)
axes[0, 2].set_xlabel('Event Number')
axes[0, 2].set_ylabel('SiPM [mV]')
axes[0, 2].set_title('SiPM Voltage')
axes[0, 2].grid(True, alpha=0.3, axis='y')

# Plot 4: Total deadtime
axes[1, 0].bar(df['Event number'], df['Total deadtime [ms]'], color='orange', alpha=0.7)
axes[1, 0].set_xlabel('Event Number')
axes[1, 0].set_ylabel('Total Deadtime [ms]')
axes[1, 0].set_title('Total Deadtime')
axes[1, 0].grid(True, alpha=0.3, axis='y')

# Plot 5: Event deadtime
axes[1, 1].bar(df['Event number'], df['Event deadtime [us]'], color='purple', alpha=0.7)
axes[1, 1].set_xlabel('Event Number')
axes[1, 1].set_ylabel('Event Deadtime [us]')
axes[1, 1].set_title('Event Deadtime')
axes[1, 1].grid(True, alpha=0.3, axis='y')

# Plot 6: Summary statistics table
axes[1, 2].axis('off')
summary_data = [
    ['Metric', 'Value'],
    ['Avg ADC', f"{df['ADC [0-1023]'].mean():.1f}"],
    ['Avg SiPM', f"{df['SiPM [mV]'].mean():.2f} mV"],
    ['Avg Total DT', f"{df['Total deadtime [ms]'].mean():.1f} ms"],
    ['Avg Event DT', f"{df['Event deadtime [us]'].mean():.0f} us"],
    ['Events', f"{len(df)}"]
]
table = axes[1, 2].table(cellText=summary_data, cellLoc='center', loc='center',
                          colWidths=[0.5, 0.5])
table.auto_set_font_size(False)
table.set_fontsize(10)
table.scale(1, 2)
axes[1, 2].set_title('Summary Statistics', fontweight='bold')

plt.tight_layout()
plt.savefig('/mnt/user-data/outputs/muon_detector_plots.png', dpi=300, bbox_inches='tight')
print("Graph saved as 'muon_detector_plots.png'")
plt.show()