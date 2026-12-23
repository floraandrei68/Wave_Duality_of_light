"""2D Tkinter Canvas renderer for the Double-Slit Experiment simulation.

Pure presentation layer: reads a read-only SimulationSnapshot and draws:
1. The wave field (color-coded amplitude) on the main simulation grid.
2. The electron/photon beam gun source, solid barrier wall with slits, and detector icon.
3. Individual particle impacts and an intensity/hit histogram on the right screen panel.
"""

from __future__ import annotations
import tkinter as tk
from src.services.models import SimulationSnapshot


class DoubleSlitCanvasRenderer:
    """Draws SimulationSnapshot frames onto a Tkinter Canvas."""

    def __init__(self, canvas: tk.Canvas, cell_size: int = 6, histogram_width: int = 160) -> None:
        """Initializes the renderer.

        Args:
            canvas: Target Tkinter Canvas widget.
            cell_size: Pixel size of each grid cell.
            histogram_width: Width in pixels reserved for the right-side detection histogram.
        """
        self._canvas = canvas
        self._cell = cell_size
        self._hist_w = histogram_width

    @staticmethod
    def _amplitude_to_color(amp: float, max_amp: float) -> str:
        """Maps a wave amplitude in [-max_amp, max_amp] to a hex color string."""
        norm = max(-1.0, min(1.0, amp / max_amp)) if max_amp > 1e-6 else 0.0
        if norm >= 0.0:
            # Dark navy -> bright cyan-white for positive crests
            r = int(15 + 180 * norm)
            g = int(25 + 210 * norm)
            b = int(45 + 210 * norm)
        else:
            # Dark navy -> deep magenta/indigo for troughs
            mag = -norm
            r = int(15 + 140 * mag)
            g = int(25 + 10 * mag)
            b = int(45 + 155 * mag)
        return f"#{r:02x}{g:02x}{b:02x}"

    def render(self, snapshot: SimulationSnapshot) -> None:
        """Clears and redraws the entire frame from a SimulationSnapshot."""
        c = self._canvas
        c.delete("all")

        cell = self._cell
        gw = snapshot.grid_width
        gh = snapshot.grid_height
        field_w = gw * cell
        field_h = gh * cell

        # Background
        c.create_rectangle(0, 0, field_w + self._hist_w, field_h, fill="#0f192d", outline="")

        # Estimate dynamic scale for wave visibility
        max_amp = 0.05
        for row in snapshot.wave_field:
            for val in row:
                a = abs(val)
                if a > max_amp:
                    max_amp = a

        # Draw wave field (skip cells with very low amplitude for smoother FPS)
        threshold = max_amp * 0.08
        for y in range(gh):
            row = snapshot.wave_field[y]
            b_row = snapshot.barrier_mask[y]
            y0 = y * cell
            for x in range(gw):
                if b_row[x]:
                    c.create_rectangle(x * cell, y0, (x + 1) * cell, y0 + cell, fill="#7b8794", outline="")
                    continue
                val = row[x]
                if abs(val) > threshold:
                    color = self._amplitude_to_color(val, max_amp)
                    c.create_rectangle(x * cell, y0, (x + 1) * cell, y0 + cell, fill=color, outline="")

        # Draw electron/photon gun source marker
        src_x = max(2, snapshot.barrier_x // 4) * cell
        src_y = (gh // 2) * cell
        c.create_rectangle(0, src_y - cell * 2, src_x, src_y + cell * 2, fill="#6c5ce7", outline="#a29bfe")
        c.create_oval(src_x - 4, src_y - 4, src_x + 4, src_y + 4, fill="#00f5d4", outline="")

        # Draw "which-way" detector badge near barrier when active
        bx_px = snapshot.barrier_x * cell + cell // 2
        if snapshot.detector_active:
            c.create_oval(bx_px - 8, 12, bx_px + 8, 28, fill="#ff4757", outline="#ffffff", width=2)
            c.create_text(bx_px + 14, 20, text="DETECTOR ON", fill="#ff6b81", anchor="w", font=("Segoe UI", 8, "bold"))

        # Draw detection screen line
        sx_px = snapshot.screen_x * cell + cell // 2
        c.create_line(sx_px, 0, sx_px, field_h, fill="#eccc68", width=2)

        # Highlight recent particle impacts on the screen
        for _, y_hit in snapshot.recent_impacts:
            py = y_hit * cell + cell // 2
            c.create_oval(sx_px - 4, py - 4, sx_px + 4, py + 4, fill="#feca57", outline="")

        # Draw right-side histogram panel for accumulated hits
        hist_x0 = field_w + 10
        max_bar_w = self._hist_w - 20
        c.create_line(field_w, 0, field_w, field_h, fill="#2f3542", width=2)
        c.create_text(
            hist_x0,
            10,
            text=f"Screen Hits: {snapshot.total_particles}",
            fill="#f1f2f6",
            anchor="nw",
            font=("Segoe UI", 9, "bold"),
        )

        max_hits = max(snapshot.particle_hits) if snapshot.particle_hits else 0
        if max_hits > 0:
            for y, hits in enumerate(snapshot.particle_hits):
                if hits > 0:
                    bar_len = (hits / max_hits) * max_bar_w
                    y0 = y * cell
                    c.create_rectangle(
                        hist_x0,
                        y0,
                        hist_x0 + bar_len,
                        y0 + cell,
                        fill="#00d2d3" if not snapshot.detector_active else "#ff9f43",
                        outline="",
                    )

        # Theoretical/instantaneous intensity overlay curve
        max_int = max(snapshot.screen_intensity) if snapshot.screen_intensity else 0.0
        if max_int > 1e-12:
            points = []
            for y, intensity in enumerate(snapshot.screen_intensity):
                px = hist_x0 + (intensity / max_int) * max_bar_w
                py = y * cell + cell / 2
                points.extend([px, py])
            if len(points) >= 4:
                c.create_line(*points, fill="#ffffff", width=1.5)