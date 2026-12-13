#!/usr/bin/env python3
"""Genera el grafo de conocimiento Q1 con Hierarchical Edge Bundling (PNG 4800x4800 + SVG)."""

import math
import os
import re
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.path import Path
import numpy as np

VAULT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
WIKILINK_RE = re.compile(r"\[\[([^\]]+)\]\]")

CATEGORY_META = [
    ("04_PM25_Sintesis", "PM2.5 · Síntesis e Inicio", "#D62728"),
    ("07_Modelos Dinamicos", "Modelos Dinámicos", "#E69F00"),
    ("08_Tres Lentes", "Tres Lentes Dinámicas", "#009E73"),
    ("09_Cuaderno MS26_D01_Cerebro", "Cuaderno MS26_D01", "#CC79A7"),
    ("03_Calidad del Aire", "Calidad del Aire", "#F26419"),
    ("01_TinyML", "TinyML Embebido", "#1F77B4"),
    ("02_LoRaWAN", "LoRaWAN y Energía", "#2CA02C"),
    ("05_Telemetria por Eventos", "Telemetría por Eventos", "#7B4EA3"),
    ("06_Citacion y Escritura", "Citación y Escritura", "#17BECF"),
]


def load_vault():
    notes = {}
    for root, dirs, files in os.walk(VAULT_DIR):
        dirs[:] = [d for d in dirs if d not in ("00_Meta", ".venv", ".obsidian", ".git")]
        for f in files:
            if f.endswith(".md"):
                stem = f[:-3]
                rel = os.path.relpath(os.path.join(root, f), VAULT_DIR)
                folder = rel.split(os.sep)[0] if os.sep in rel else "04_PM25_Sintesis"
                notes[stem] = {"path": os.path.join(root, f), "cat": folder}

    edges = set()
    adj = defaultdict(set)
    for stem, info in notes.items():
        with open(info["path"], "r", encoding="utf-8") as fh:
            text = re.sub(r"```.*?```", "", fh.read(), flags=re.DOTALL)
        for m in WIKILINK_RE.finditer(text):
            target = m.group(1).split("|", 1)[0].split("#", 1)[0].strip()
            if target in notes and target != stem:
                e = tuple(sorted((stem, target)))
                edges.add(e)
                adj[stem].add(target)
                adj[target].add(stem)

    return notes, sorted(edges), {k: len(adj[k]) for k in notes}


def bezier_cubic(p0, p1, p2, p3, n=48):
    t = np.linspace(0, 1, n)[:, None]
    pts = ((1 - t) ** 3) * p0 + 3 * ((1 - t) ** 2) * t * p1 + 3 * (1 - t) * (t ** 2) * p2 + (t ** 3) * p3
    return pts[:, 0], pts[:, 1]


def main():
    notes, edges, degrees = load_vault()
    cat_order = [c[0] for c in CATEGORY_META]
    cat_label = {c[0]: c[1] for c in CATEGORY_META}
    cat_color = {c[0]: c[2] for c in CATEGORY_META}

    grouped = defaultdict(list)
    for stem, info in notes.items():
        grouped[info["cat"]].append(stem)

    for cat in grouped:
        grouped[cat].sort(key=lambda s: (not s.startswith("MOC"), -degrees[s], s))

    gap_slots = 2.6
    total_slots = len(notes) + gap_slots * len(cat_order)
    start_angle = math.pi / 2.0

    angles = {}
    cat_spans = {}
    cursor = 0.0
    for cat in cat_order:
        items = grouped[cat]
        if not items:
            continue
        first_a = start_angle - 2 * math.pi * (cursor / total_slots)
        for item in items:
            a = start_angle - 2 * math.pi * (cursor / total_slots)
            angles[item] = a
            cursor += 1.0
        last_a = start_angle - 2 * math.pi * ((cursor - 1.0) / total_slots)
        cat_spans[cat] = (first_a, last_a)
        cursor += gap_slots

    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Liberation Sans", "Arial"]

    fig = plt.figure(figsize=(16, 16), dpi=300, facecolor="#FFFFFF")
    ax = fig.add_axes([0.03, 0.03, 0.94, 0.87], facecolor="#FFFFFF")
    ax.set_aspect("equal")
    ax.axis("off")

    R = 1.0
    pos = {s: np.array([R * math.cos(a), R * math.sin(a)]) for s, a in angles.items()}

    # Draw inter-category edges first (grey), then intra-category edges (colored)
    inter_edges = []
    intra_edges = []
    for u, v in edges:
        if notes[u]["cat"] == notes[v]["cat"]:
            intra_edges.append((u, v))
        else:
            inter_edges.append((u, v))

    def draw_bundled(u, v, color, alpha, lw, beta):
        au, av = angles[u], angles[v]
        dtheta = abs(math.atan2(math.sin(av - au), math.cos(av - au)))
        # Pull control points toward the centre proportional to angular distance
        pull = 1.0 - beta * (0.35 + 0.65 * (dtheta / math.pi))
        pull = max(0.05, min(0.92, pull))
        p0 = pos[u]
        p3 = pos[v]
        p1 = pull * p0
        p2 = pull * p3
        xs, ys = bezier_cubic(p0, p1, p2, p3, n=42)
        ax.plot(xs, ys, color=color, alpha=alpha, linewidth=lw, solid_capstyle="round", zorder=1 if color == "#8C929A" else 2)

    for u, v in inter_edges:
        draw_bundled(u, v, "#8C929A", alpha=0.25, lw=0.55, beta=0.88)

    for u, v in intra_edges:
        c = cat_color[notes[u]["cat"]]
        draw_bundled(u, v, c, alpha=0.50, lw=0.90, beta=0.72)

    # Outer category arcs
    R_arc = 1.042
    pad = 0.015
    for cat in cat_order:
        if cat not in cat_spans:
            continue
        a1, a2 = cat_spans[cat]
        # a1 >= a2 because cursor moves clockwise
        ts = np.linspace(a2 - pad, a1 + pad, 120)
        ax.plot(R_arc * np.cos(ts), R_arc * np.sin(ts), color=cat_color[cat], linewidth=4.8, solid_capstyle="round", zorder=3)

    # Nodes
    for s, p in pos.items():
        deg = degrees[s]
        c = cat_color[notes[s]["cat"]]
        size = 24 + 13.5 * deg
        ax.scatter(p[0], p[1], s=size, color=c, edgecolors="#FFFFFF", linewidths=0.75, zorder=4)

    # Radial labels
    R_lbl = 1.068
    for s, a in angles.items():
        deg_ang = math.degrees(a) % 360.0
        x = R_lbl * math.cos(a)
        y = R_lbl * math.sin(a)
        if 90.0 < deg_ang < 270.0:
            rot = deg_ang + 180.0
            ha = "right"
        else:
            rot = deg_ang
            ha = "left"
        is_hub = degrees[s] >= 10 or s.startswith("MOC") or s == "🏠 Inicio"
        lbl = s.replace("🏠 ", "")
        ax.text(
            x, y, lbl,
            fontsize=6.1 if is_hub else 5.5,
            fontweight="bold" if is_hub else "normal",
            color="#1A1A1A" if is_hub else "#333333",
            ha=ha, va="center",
            rotation=rot, rotation_mode="anchor",
            zorder=5,
        )

    ax.set_xlim(-1.92, 1.92)
    ax.set_ylim(-1.90, 1.96)

    # Header
    fig.text(
        0.5, 0.975,
        "Grafo de Conocimiento — Bóveda M&S 2026-II (Universidad del Magdalena)",
        ha="center", va="top", fontsize=17, fontweight="bold", color="#111111",
    )
    fig.text(
        0.5, 0.950,
        f"Hierarchical Edge Bundling · {len(notes)} notas · {len(edges)} conexiones ({len(intra_edges)} intra-categoría, {len(inter_edges)} inter-categoría)",
        ha="center", va="top", fontsize=10.5, color="#555555",
    )

    # Category legend (top-left)
    cat_handles = [
        mpatches.Patch(color=cat_color[c], label=f"{cat_label[c]} ({len(grouped[c])})")
        for c in cat_order if grouped[c]
    ]
    leg1 = fig.legend(
        handles=cat_handles,
        title="Categorías temáticas",
        title_fontsize=9.0,
        fontsize=8.0,
        loc="lower left",
        bbox_to_anchor=(0.015, 0.015),
        frameon=True,
        facecolor="#FAFAFA",
        edgecolor="#DDDDDD",
        ncol=2,
    )
    leg1.get_title().set_fontweight("bold")

    # Visual encoding legend (bottom-right)
    fig.text(
        0.985, 0.020,
        "Codificación visual:\n"
        "• Edges bundled toward the centre by angular distance\n"
        "• Líneas de color: enlaces dentro de la misma categoría\n"
        "• Líneas grises: enlaces cruzados entre categorías\n"
        "• Tamaño del nodo ∝ grado de conectividad (enlaces)",
        ha="right", va="bottom", fontsize=8.0, color="#333333",
        bbox=dict(boxstyle="round,pad=0.5", facecolor="#FAFAFA", edgecolor="#DDDDDD"),
    )

    out_png = os.path.join(VAULT_DIR, "grafo_conocimiento_boveda.png")
    out_svg = os.path.join(VAULT_DIR, "grafo_conocimiento_boveda.svg")
    fig.savefig(out_png, dpi=300, facecolor="#FFFFFF")
    fig.savefig(out_svg, facecolor="#FFFFFF")
    plt.close(fig)
    print(f"Saved {out_png} and {out_svg}")


if __name__ == "__main__":
    main()
