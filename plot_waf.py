#!/usr/bin/env python3
"""
MinIO WARP WAF Visualization
Generates beautiful graphs showing Write Amplification Factor benefits
of XFS 16 KiB vs 4 KiB block sizes
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle
import seaborn as sns

# Set the style for beautiful plots
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 10)
plt.rcParams['font.size'] = 11
plt.rcParams['axes.labelsize'] = 12
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['legend.fontsize'] = 11
plt.rcParams['xtick.labelsize'] = 10
plt.rcParams['ytick.labelsize'] = 10

def load_data():
    """Load and parse the CSV data"""
    # Read the CSV file
    df = pd.read_csv('simplifed-waf-minio.csv', header=None)

    # Find the split point between the two datasets
    split_idx = df[df[0] == 'xfs_4KB_1MBobj'].index[0]

    # Extract random object size data
    rand_data = df.iloc[1:split_idx-2, :2].copy()
    rand_data.columns = ['xfs_4KB', 'xfs_16KB']
    rand_data = rand_data.apply(pd.to_numeric, errors='coerce')
    rand_data['minute'] = range(1, len(rand_data) + 1)
    rand_benefit = float(df.iloc[split_idx-2, 1])

    # Extract 1 MiB object size data
    fixed_data = df.iloc[split_idx+1:, :2].copy()
    fixed_data = fixed_data[fixed_data[0].notna()]

    # Find where the benefit line is
    benefit_line = fixed_data[fixed_data[0].astype(str).str.contains('WAF benefits', na=False)]
    if not benefit_line.empty:
        fixed_benefit_idx = benefit_line.index[0]
        fixed_benefit = float(df.loc[fixed_benefit_idx, 1])
        fixed_data = fixed_data.loc[:fixed_benefit_idx-1]

    fixed_data.columns = ['xfs_4KB', 'xfs_16KB']
    fixed_data = fixed_data.apply(pd.to_numeric, errors='coerce')
    fixed_data = fixed_data.dropna()
    fixed_data['minute'] = range(1, len(fixed_data) + 1)

    return rand_data, rand_benefit, fixed_data, fixed_benefit

def create_beautiful_plot(ax, data, title, benefit_pct, color_4k, color_16k):
    """Create a beautiful plot with enhanced visualization"""

    # Plot the data with gradient-like appearance
    line1 = ax.plot(data['minute'], data['xfs_4KB'],
                    linewidth=2.5, label='XFS 4 KiB blocks',
                    color=color_4k, alpha=0.9, zorder=3)
    line2 = ax.plot(data['minute'], data['xfs_16KB'],
                    linewidth=2.5, label='XFS 16 KiB blocks',
                    color=color_16k, alpha=0.9, zorder=3)

    # Fill area between lines to show improvement
    ax.fill_between(data['minute'], data['xfs_4KB'], data['xfs_16KB'],
                     where=(data['xfs_4KB'] >= data['xfs_16KB']),
                     alpha=0.2, color='green', label='WAF Improvement Area',
                     interpolate=True, zorder=1)

    # Add subtle fill under each line
    ax.fill_between(data['minute'], 1.0, data['xfs_4KB'],
                     alpha=0.08, color=color_4k, zorder=0)
    ax.fill_between(data['minute'], 1.0, data['xfs_16KB'],
                     alpha=0.08, color=color_16k, zorder=0)

    # Add horizontal reference line at WAF = 1.0 (ideal)
    ax.axhline(y=1.0, color='gray', linestyle='--', linewidth=1.5,
               alpha=0.5, label='Ideal WAF (1.0)', zorder=2)

    # Styling
    ax.set_xlabel('Time (minutes)', fontweight='bold', fontsize=12)
    ax.set_ylabel('Write Amplification Factor (WAF)', fontweight='bold', fontsize=12)
    ax.set_title(title, fontweight='bold', fontsize=14, pad=20)

    # Add benefit annotation
    max_waf_4k = data['xfs_4KB'].max()
    max_waf_16k = data['xfs_16KB'].max()

    # Create a prominent benefit box
    benefit_text = f'WAF Benefit: {benefit_pct:.2f}%\n16 KiB blocks reduce\nwrite amplification'

    ax.text(0.5, 0.97, benefit_text,
            transform=ax.transAxes,
            fontsize=12,
            fontweight='bold',
            verticalalignment='top',
            horizontalalignment='center',
            bbox=dict(boxstyle='round,pad=0.8', facecolor='lightgreen',
                     edgecolor='darkgreen', alpha=0.8, linewidth=2),
            zorder=10)

    # Add final WAF values annotation
    final_4k = data['xfs_4KB'].iloc[-1]
    final_16k = data['xfs_16KB'].iloc[-1]

    final_text = f'Final WAF:\n4 KiB: {final_4k:.2f}\n16 KiB: {final_16k:.2f}'
    ax.text(0.02, 0.97, final_text,
            transform=ax.transAxes,
            fontsize=10,
            verticalalignment='top',
            horizontalalignment='left',
            bbox=dict(boxstyle='round,pad=0.6', facecolor='white',
                     edgecolor='gray', alpha=0.9, linewidth=1.5),
            zorder=10)

    # Enhanced legend
    ax.legend(loc='upper left', framealpha=0.95, edgecolor='black',
              fancybox=True, shadow=True, bbox_to_anchor=(0.02, 0.75))

    # Grid styling
    ax.grid(True, alpha=0.3, linestyle='-', linewidth=0.5)
    ax.set_axisbelow(True)

    # Set y-axis to start from 0 or slightly below minimum
    y_min = min(data['xfs_4KB'].min(), data['xfs_16KB'].min())
    y_max = max(data['xfs_4KB'].max(), data['xfs_16KB'].max())
    ax.set_ylim(max(0, y_min - 0.1), y_max + 0.2)

    # Ensure x-axis starts at 0
    ax.set_xlim(0, data['minute'].max() + 1)

    return ax

def main():
    """Main function to generate the plots"""
    print("Loading WAF data...")
    rand_data, rand_benefit, fixed_data, fixed_benefit = load_data()

    print(f"Random objects - WAF benefit: {rand_benefit:.2f}%")
    print(f"Fixed 1 MiB objects - WAF benefit: {fixed_benefit:.2f}%")

    # Create figure with two subplots
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 12))

    # Color scheme - Samsung theme colors
    color_4k = '#FF6B35'   # Samsung Orange for 4 KiB (higher WAF = worse)
    color_16k = '#1428A0'  # Samsung Blue for 16 KiB (better performance)

    # Create plots
    print("Generating graphs...")
    create_beautiful_plot(ax1, rand_data,
                         'MinIO WARP on XFS: Random Object Sizes',
                         rand_benefit, color_4k, color_16k)

    create_beautiful_plot(ax2, fixed_data,
                         'MinIO WARP on XFS: Fixed 1 MiB Object Size',
                         fixed_benefit, color_4k, color_16k)

    # Overall title
    fig.suptitle('XFS Block Size Impact on Write Amplification Factor (WAF)\n' +
                 'Comparing 4 KiB vs 16 KiB Block Sizes',
                 fontsize=16, fontweight='bold', y=0.995)

    # Adjust layout
    plt.tight_layout(rect=[0, 0, 1, 0.99])

    # Save the figure
    output_file = 'waf_comparison.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    print(f"\nGraph saved as: {output_file}")

    # Also create individual plots for clarity
    print("Creating individual graphs...")

    # Random objects plot
    fig1, ax = plt.subplots(figsize=(12, 7))
    create_beautiful_plot(ax, rand_data,
                         'MinIO WARP on XFS: Random Object Sizes',
                         rand_benefit, color_4k, color_16k)
    plt.tight_layout()
    plt.savefig('waf_random_objects.png', dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    print("  - waf_random_objects.png")

    # Fixed 1 MiB objects plot
    fig2, ax = plt.subplots(figsize=(12, 7))
    create_beautiful_plot(ax, fixed_data,
                         'MinIO WARP on XFS: Fixed 1 MiB Object Size',
                         fixed_benefit, color_4k, color_16k)
    plt.tight_layout()
    plt.savefig('waf_fixed_1mb.png', dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    print("  - waf_fixed_1mb.png")

    print("\nAll graphs generated successfully!")
    print("\nKey Insights:")
    print(f"  • 16 KiB blocks provide {rand_benefit:.2f}% WAF benefit for random object sizes")
    print(f"  • 16 KiB blocks provide {fixed_benefit:.2f}% WAF benefit for fixed 1 MiB objects")
    print(f"  • Larger block sizes significantly reduce write amplification over time")

if __name__ == '__main__':
    main()
