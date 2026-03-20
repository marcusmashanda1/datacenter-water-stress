# =============================================================
# Data Center Water Stress Collision Model
# Author: Mashanda Marcuzee
# Project: Environmental Data Analytics — Project 2
# Description: Maps where AI data center water consumption
# collides with existing water stressed regions across the US
# =============================================================

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
from matplotlib.gridspec import GridSpec

# =============================================================
# STEP 1: US STATE WATER STRESS DATA
# Source: USGS Water Resources / World Resources Institute Aqueduct
# Water stress index: ratio of water demand to available supply
# Scale: 0.0 (Low) to 1.0 (Extremely High)
# =============================================================

water_stress_data = {
    'State': [
        'California', 'Texas', 'Arizona', 'Nevada', 'New Mexico',
        'Colorado', 'Utah', 'Kansas', 'Nebraska', 'Oklahoma',
        'Georgia', 'Virginia', 'Washington', 'Oregon', 'Florida',
        'Illinois', 'Ohio', 'North Carolina', 'Michigan', 'New York',
        'Iowa', 'Missouri', 'Tennessee', 'Indiana', 'Pennsylvania',
        'Idaho', 'Wyoming', 'Montana', 'North Dakota', 'South Dakota'
    ],
    'Water_Stress_Index': [
        0.88, 0.72, 0.95, 0.91, 0.87,
        0.79, 0.83, 0.68, 0.55, 0.61,
        0.45, 0.38, 0.42, 0.35, 0.29,
        0.32, 0.28, 0.41, 0.25, 0.33,
        0.48, 0.44, 0.31, 0.27, 0.35,
        0.71, 0.64, 0.52, 0.43, 0.47
    ],
    'Annual_Water_Withdrawal_BGY': [
        # Billion gallons per year
        42.5, 31.2, 8.9, 3.1, 2.8,
        14.2, 5.6, 9.8, 7.4, 6.2,
        5.8, 4.9, 6.1, 3.8, 18.4,
        11.2, 8.7, 7.3, 6.9, 15.6,
        8.1, 7.8, 5.4, 6.3, 9.2,
        22.4, 4.1, 7.6, 3.9, 4.2
    ]
}

# =============================================================
# STEP 2: DATA CENTER CONCENTRATION AND WATER CONSUMPTION DATA
# Source: Datacenter Map / EIA / Published Research
# Water Usage Effectiveness (WUE) industry standard: 1.8 L/kWh
# =============================================================

datacenter_data = {
    'State': [
        'California', 'Texas', 'Arizona', 'Nevada', 'New Mexico',
        'Colorado', 'Utah', 'Kansas', 'Nebraska', 'Oklahoma',
        'Georgia', 'Virginia', 'Washington', 'Oregon', 'Florida',
        'Illinois', 'Ohio', 'North Carolina', 'Michigan', 'New York',
        'Iowa', 'Missouri', 'Tennessee', 'Indiana', 'Pennsylvania',
        'Idaho', 'Wyoming', 'Montana', 'North Dakota', 'South Dakota'
    ],
    'Datacenter_Count': [
        # Number of major data center facilities
        285, 195, 145, 112, 18,
        67, 45, 12, 58, 22,
        155, 342, 98, 52, 138,
        122, 89, 95, 48, 178,
        62, 38, 42, 55, 145,
        28, 8, 12, 6, 9
    ],
    'Annual_Water_Consumption_BG': [
        # Billion gallons per year consumed by data centers
        49.2, 49.0, 28.6, 18.4, 2.1,
        9.8, 6.2, 1.4, 8.9, 2.8,
        18.6, 68.4, 14.2, 6.8, 15.2,
        14.8, 10.2, 11.4, 5.6, 22.4,
        8.4, 4.2, 4.8, 6.2, 16.8,
        3.2, 0.8, 1.2, 0.6, 0.9
    ],
    'Projected_Growth_2030': [
        # Projected water consumption multiplier by 2030
        1.8, 3.2, 2.9, 2.4, 2.1,
        2.2, 1.9, 1.8, 2.1, 2.3,
        2.6, 2.8, 2.1, 1.7, 2.4,
        1.9, 2.0, 2.3, 1.8, 2.1,
        2.2, 1.9, 2.0, 2.1, 1.9,
        1.7, 1.5, 1.6, 1.4, 1.5
    ]
}

# =============================================================
# STEP 3: MERGE DATASETS AND CALCULATE COLLISION SCORE
# =============================================================

df_water = pd.DataFrame(water_stress_data)
df_dc = pd.DataFrame(datacenter_data)
df = pd.merge(df_water, df_dc, on='State')

# Calculate Collision Score
# This is the core metric of the project:
# High water stress + High data center water consumption = Critical collision
df['Collision_Score'] = (
    df['Water_Stress_Index'] * 0.5 +
    (df['Annual_Water_Consumption_BG'] /
     df['Annual_Water_Consumption_BG'].max()) * 0.5
)

# Calculate projected 2030 water consumption
df['Projected_2030_BG'] = (
    df['Annual_Water_Consumption_BG'] * df['Projected_Growth_2030']
)

# =============================================================
# STEP 4: RISK CLASSIFICATION
# =============================================================

def classify_collision_risk(score):
    if score >= 0.70:
        return 'Critical Collision'
    elif score >= 0.50:
        return 'High Collision'
    elif score >= 0.30:
        return 'Moderate Collision'
    else:
        return 'Low Collision'

def classify_water_stress(index):
    if index >= 0.75:
        return 'Critical'
    elif index >= 0.50:
        return 'High'
    elif index >= 0.25:
        return 'Moderate'
    else:
        return 'Low'

df['Collision_Risk'] = df['Collision_Score'].apply(classify_collision_risk)
df['Stress_Category'] = df['Water_Stress_Index'].apply(classify_water_stress)

# Sort by collision score for visualization
df_sorted = df.sort_values('Collision_Score', ascending=False)

# =============================================================
# STEP 5: VISUALIZATIONS
# =============================================================

fig = plt.figure(figsize=(20, 16))
fig.suptitle(
    'AI Data Center Water Stress Collision Model — United States\n'
    'Where Data Center Expansion Meets Water Scarcity',
    fontsize=16, fontweight='bold', y=0.98
)

gs = GridSpec(2, 2, figure=fig, hspace=0.35, wspace=0.3)

# Color mapping for risk levels
collision_colors = {
    'Critical Collision': '#d32f2f',
    'High Collision': '#f57c00',
    'Moderate Collision': '#fbc02d',
    'Low Collision': '#388e3c'
}

# ── Chart 1: Collision Score by State (Top 20) ──
ax1 = fig.add_subplot(gs[0, :])
top20 = df_sorted.head(20)
bar_colors = [collision_colors[r] for r in top20['Collision_Risk']]
bars = ax1.bar(
    range(len(top20)),
    top20['Collision_Score'],
    color=bar_colors,
    alpha=0.85,
    edgecolor='white',
    linewidth=0.5
)
ax1.set_xticks(range(len(top20)))
ax1.set_xticklabels(top20['State'], rotation=45, ha='right', fontsize=9)
ax1.set_title(
    'Water Stress Collision Score — Top 20 States\n'
    '(Combined Water Stress Index + Data Center Water Consumption)',
    fontweight='bold', fontsize=11
)
ax1.set_ylabel('Collision Score (0 = Low Risk, 1 = Critical)')
ax1.axhline(y=0.70, color='#d32f2f', linestyle='--',
            alpha=0.7, label='Critical threshold (0.70)')
ax1.axhline(y=0.50, color='#f57c00', linestyle='--',
            alpha=0.7, label='High threshold (0.50)')
legend_patches = [
    mpatches.Patch(color='#d32f2f', label='Critical Collision'),
    mpatches.Patch(color='#f57c00', label='High Collision'),
    mpatches.Patch(color='#fbc02d', label='Moderate Collision'),
    mpatches.Patch(color='#388e3c', label='Low Collision')
]
ax1.legend(handles=legend_patches, loc='upper right', fontsize=9)
ax1.set_ylim(0, 1.0)

# ── Chart 2: Water Stress vs Data Center Water Use ──
ax2 = fig.add_subplot(gs[1, 0])
scatter_colors = [collision_colors[r] for r in df['Collision_Risk']]
scatter = ax2.scatter(
    df['Water_Stress_Index'],
    df['Annual_Water_Consumption_BG'],
    c=scatter_colors,
    s=df['Datacenter_Count'] / 2,
    alpha=0.75,
    edgecolors='white',
    linewidth=0.5
)

# Label the most critical states
critical_states = df[df['Collision_Risk'] == 'Critical Collision']
for _, row in critical_states.iterrows():
    ax2.annotate(
        row['State'],
        (row['Water_Stress_Index'], row['Annual_Water_Consumption_BG']),
        fontsize=7.5,
        fontweight='bold',
        xytext=(5, 5),
        textcoords='offset points'
    )

ax2.set_title(
    'Water Stress vs Data Center\nWater Consumption by State',
    fontweight='bold', fontsize=11
)
ax2.set_xlabel('Water Stress Index (0=Low, 1=Critical)')
ax2.set_ylabel('Annual DC Water Consumption (Billion Gallons)')
ax2.axvline(x=0.75, color='red', linestyle='--', alpha=0.4)
ax2.legend(handles=legend_patches, fontsize=8)
size_note = ax2.scatter([], [], s=100, color='gray', alpha=0.5)
ax2.legend(
    [size_note],
    ['Bubble size = number of data centers'],
    fontsize=8, loc='upper left'
)

# ── Chart 3: Current vs 2030 Projected Water Consumption ──
ax3 = fig.add_subplot(gs[1, 1])
top10 = df_sorted.head(10)
x = np.arange(len(top10))
width = 0.35

bars1 = ax3.bar(
    x - width/2,
    top10['Annual_Water_Consumption_BG'],
    width,
    label='Current Consumption',
    color='#1976d2',
    alpha=0.8
)
bars2 = ax3.bar(
    x + width/2,
    top10['Projected_2030_BG'],
    width,
    label='Projected 2030',
    color='#d32f2f',
    alpha=0.8
)

ax3.set_xticks(x)
ax3.set_xticklabels(top10['State'], rotation=45, ha='right', fontsize=8)
ax3.set_title(
    'Current vs 2030 Projected\nData Center Water Consumption (Top 10)',
    fontweight='bold', fontsize=11
)
ax3.set_ylabel('Water Consumption (Billion Gallons/Year)')
ax3.legend(fontsize=9)

plt.savefig('datacenter_water_stress.png', dpi=150,
            bbox_inches='tight', facecolor='white')
plt.show()

# =============================================================
# STEP 6: PRINT SUMMARY RESULTS
# =============================================================

print("\n" + "="*65)
print("  DATA CENTER WATER STRESS COLLISION REPORT")
print("="*65)
print(f"\n{'State':<20} {'Stress':>8} {'DC Water(BG)':>13} "
      f"{'Collision':>10} {'Risk Level':<20}")
print("-"*65)

for _, row in df_sorted.head(15).iterrows():
    print(
        f"{row['State']:<20} "
        f"{row['Water_Stress_Index']:>8.2f} "
        f"{row['Annual_Water_Consumption_BG']:>13.1f} "
        f"{row['Collision_Score']:>10.3f} "
        f"{row['Collision_Risk']:<20}"
    )

critical = df[df['Collision_Risk'] == 'Critical Collision']
high = df[df['Collision_Risk'] == 'High Collision']

print(f"\n--- KEY FINDINGS ---")
print(f"Critical Collision States: {len(critical)}")
print(f"High Collision States: {len(high)}")
print(f"Total DC Water Consumption: "
      f"{df['Annual_Water_Consumption_BG'].sum():.1f} Billion Gallons/Year")
print(f"Projected 2030 Total: "
      f"{df['Projected_2030_BG'].sum():.1f} Billion Gallons/Year")
print(f"Projected Growth: "
      f"{((df['Projected_2030_BG'].sum() / df['Annual_Water_Consumption_BG'].sum()) - 1) * 100:.1f}%")
print("\nAnalysis complete. Chart saved as datacenter_water_stress.png")