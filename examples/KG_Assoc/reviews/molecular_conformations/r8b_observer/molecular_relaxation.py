"""Copy alongside the derived CSVs and run python3 molecular_relaxation.py."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
FORMATS = ('pdf', 'png')
SIZE = (9, 6)
DPI = 180
FONT = 10
STYLES = {
    'arm_vector': ('Arm vector (lab)', '-'),
    'first_chord': ('First chord (lab)', ':'),
    'second_chord': ('Second chord (lab)', '--'),
    'extension_squared': ('Squared extension', '-'),
    'bend_cosine': ('Chord-angle cosine', '--'),
}


def main():
    plt.rcParams.update({'font.size': FONT})
    fig, axes = plt.subplots(2, 2, figsize=SIZE, layout='constrained')
    curves = {}
    with (HERE/'correlations.csv').open() as stream:
        for row in csv.DictReader(stream):
            curves.setdefault((row['star'], row['observable']), []).append(
                (float(row['lag']), float(row['correlation'])))
    for (star, observable), values in curves.items():
        label, style = STYLES[observable]
        target = axes[0, 0] if 'lab' in label else axes[0, 1]
        positive_time = [pair for pair in values if pair[0] > 0]
        if positive_time:
            target.semilogx(*zip(*positive_time), linestyle=style, label=f'{star} · {label}')
    for target in axes[0]:
        target.axhline(0, lw=.5, color='black')
        target.set(xlabel=r'Lag ($\tau$)', ylabel='Signed autocorrelation')
        if target.get_legend_handles_labels()[0]:
            target.legend()
    distributions = {}
    with (HERE/'distributions.csv').open() as stream:
        for row in csv.DictReader(stream):
            distributions.setdefault((row['star'], row['observable']), []).append(row)
    for (star, observable), bins in distributions.items():
        target = axes[1, 0] if observable == 'Rg' else axes[1, 1]
        total = sum(int(row['count']) for row in bins)
        target.stairs([int(row['count'])/total for row in bins],
                      [float(bins[0]['lower']), *(float(row['upper']) for row in bins)],
                      label=f'Star {star}')
    for target, label in zip(axes[1], (r'$R_g$', 'Arm extension')):
        target.set(xlabel=label + r' ($\sigma$)', ylabel='Probability per bin')
        target.legend()
    for extension in FORMATS:
        fig.savefig(HERE/f'{Path(__file__).stem}.{extension}', dpi=DPI)


if __name__ == '__main__':
    main()
