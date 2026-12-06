"""Readable static figures for the R1 report; no dataset loading here."""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import PercentFormatter


def make_figures(weekly: list[dict], articles, customers, repeats: list[dict], directory: Path, top_k: int = 100) -> list[str]:
    directory.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({'font.size': 11, 'axes.spines.top': False, 'axes.spines.right': False})
    paths = []

    def save(fig, name):
        fig.savefig(directory / name, dpi=150, bbox_inches='tight')
        plt.close(fig)
        paths.append(name)

    weeks = [row['week'] for row in weekly]
    fig, axes = plt.subplots(2, 1, figsize=(10, 7), layout='constrained')
    axes[0].bar(weeks, [r['transactions'] for r in weekly], color='#277da1')
    axes[0].set(ylabel='Purchase records', title='Full development data: weekly purchase volume', xticks=weeks)
    axes[0].ticklabel_format(axis='y', style='plain')
    axes[1].plot(weeks[1:], [r['previous_week_top_k_jaccard'] for r in weekly[1:]], 'o-', color='#f3722c')
    axes[1].set(xlabel='Development week (compared with preceding week)', ylabel=f'Top-{top_k} article Jaccard',
                ylim=(0, 1), xticks=weeks, title='Popular-article turnover • ties broken by article ID')
    save(fig, 'weekly-shift.png')

    fig, axes = plt.subplots(2, 2, figsize=(12, 8), layout='constrained')
    counts = articles['purchases'].to_numpy(dtype=np.int64)
    if len(counts):
        axes[0, 0].plot(np.arange(1, len(counts) + 1) / len(counts), np.cumsum(counts) / counts.sum(), color='#277da1')
        axes[0, 0].plot([0, 1], [0, 1], '--', color='gray', label='Equal popularity')
        axes[0, 0].legend()
        axes[0, 1].loglog(np.arange(1, len(counts) + 1), counts, color='#277da1')
    axes[0, 0].set(title='Concentration of article purchases', xlabel='Fraction of articles (most popular first)', ylabel='Cumulative transaction share')
    axes[0, 0].xaxis.set_major_formatter(PercentFormatter(1))
    axes[0, 0].yaxis.set_major_formatter(PercentFormatter(1))
    axes[0, 1].set(title='Article popularity and the long tail', xlabel='Article popularity rank (log)', ylabel='Purchases per article (log)')
    for ax, data, name in [(axes[1, 0], articles, 'article'), (axes[1, 1], customers, 'customer')]:
        values = data['purchases'].to_numpy(dtype=np.int64)
        if len(values):
            bins = np.unique(np.geomspace(1, max(2, values.max() + 1), 35))
            ax.hist(values, bins=bins, color='#43aa8b', edgecolor='white')
            ax.set_xscale('log')
            ax.set_yscale('log')
        ax.set(title=f'Purchase-frequency distribution by {name}', xlabel=f'Purchases per {name} (log bins)', ylabel=f'Number of {name}s (log)')
    fig.suptitle('Full W1–W11 • transaction counts include repeated purchases', fontsize=14)
    save(fig, 'popularity.png')

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), layout='constrained')
    for key, label, color in [('new_customer_share', 'Customers', '#277da1'), ('new_article_share', 'Articles', '#f3722c')]:
        axes[0].plot(weeks[1:], [r['novelty'][key] for r in weekly[1:]], 'o-', label=label, color=color)
    axes[0].set(title='Unseen in earlier available weeks', xlabel='Development week', ylabel='Share of weekly distinct entities', xticks=weeks[1:])
    axes[0].yaxis.set_major_formatter(PercentFormatter(1))
    axes[0].legend()
    x = np.arange(len(repeats))
    axes[1].bar(x - .18, [r['transaction_repeat_share'] or 0 for r in repeats], .36, label='Purchase records', color='#277da1')
    axes[1].bar(x + .18, [r['distinct_pair_repeat_share'] or 0 for r in repeats], .36, label='Distinct customer–article pairs', color='#43aa8b')
    axes[1].set(title='Pairs seen strictly before the label week', xlabel='Development label week', ylabel='Repeat share', xticks=x, xticklabels=[f'W{r["week"]}' for r in repeats])
    axes[1].yaxis.set_major_formatter(PercentFormatter(1))
    axes[1].legend(fontsize=9)
    fig.suptitle('Available history starts at W1; “unseen” does not mean new to H&M', fontsize=13)
    save(fig, 'novelty-repeats.png')
    return paths
