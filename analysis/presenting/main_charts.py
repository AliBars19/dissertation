import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as pyp
import numpy

BLUE = "#0084ff"
DARK = "#333333"
MUTED = "#666666"
GRID = "#E6E6E6"
GREY = "#b0b0b0"

LINE_NAMES = {
    "bakerloo": "Bakerloo", 
    "central": "Central", 
    "circle": "Circle", 
    "district": "District",
    "hammersmith-city": "Hammersmith & City", 
    "jubilee": "Jubilee", 
    "metropolitan": "Metropolitan",
    "northern": "Northern", 
    "piccadilly": "Piccadilly",
    "victoria": "Victoria", 
    "waterloo-city": "Waterloo & City"}

def heatmap(table, columns, values, title, out_path, percent=False):# one row per line, one column per bin, the number in each cell
    grid = table.pivot(index="line_id", columns=columns, values=values)
    grid = grid[[c for c in grid.columns if grid[c].notna().any()]]
    figure, axis = pyp.subplots(figsize=(9, 5.5))
    axis.imshow(grid.to_numpy(dtype=float), cmap="Blues", aspect="auto")
    top = numpy.nanmax(grid.to_numpy(dtype=float))
    for row in range(grid.shape[0]):
        for col in range(grid.shape[1]):
            value = grid.iat[row, col]
            if numpy.isnan(value):
                continue
            text = f"{value:.0%}" if percent else f"{value:.0f}"
            axis.text(col, row, text, ha="center", va="center", fontsize=8, color="white" if value > top * 0.6 else DARK)
    axis.set_xticks(range(grid.shape[1]), grid.columns)
    axis.set_yticks(range(grid.shape[0]), [LINE_NAMES.get(n, n) for n in grid.index])
    axis.tick_params(length=0)
    axis.spines[:].set_visible(False)
    axis.set_title(title, loc="left")
    figure.tight_layout()
    figure.savefig(out_path, dpi=200)
    pyp.close(figure)

def h1_chart(h1, interval, out_path):
    rows = h1.drop(index="all lines").sort_values("tfl_median_abs_s")
    figure, axis = pyp.subplots(figsize=(8, 5.5))
    y = range(len(rows))
    axis.hlines(y, rows["corrected_median_abs_s"], rows["tfl_median_abs_s"], color=GRID, linewidth=3)
    axis.scatter(rows["tfl_median_abs_s"], y, color=GREY, s=60, label="TfL", zorder=3)
    axis.scatter(rows["corrected_median_abs_s"], y, color=BLUE, s=60, label="Corrected", zorder=3)
    axis.set_yticks(list(y), [LINE_NAMES.get(n, n) for n in rows.index])
    axis.set_xlabel("Median absolute error (s)")
    axis.set_xlim(0, None)
    pooled = h1.loc["all lines"]
    axis.set_title(f"All lines: {pooled['tfl_median_abs_s']:.1f} s for TfL, {pooled['corrected_median_abs_s']:.1f} s corrected"
                   f"\n(gain {interval[0]:.1f} to {interval[1]:.1f} s, 95% interval over train-days)", loc="left")
    axis.legend(frameon=False, loc="lower right")
    axis.spines[["top", "right"]].set_visible(False)
    axis.grid(axis="x", color=GRID)
    axis.set_axisbelow(True)
    figure.tight_layout()
    figure.savefig(out_path, dpi=200)
    pyp.close(figure)

def next_train_chart(next_trains, out_path):
    rows = next_trains.set_index("line_id").sort_values("timetable_median_abs_s")
    figure, axis = pyp.subplots(figsize=(8, 5.5))
    y = numpy.arange(len(rows))
    for column, colour, label in [("timetable_median_abs_s", DARK, "Timetable"), ("tfl_median_abs_s", GREY, "TfL"), ("corrected_median_abs_s", BLUE, "Corrected")]:
        axis.scatter(rows[column], y, color=colour, s=60, label=label, zorder=3)
    axis.set_yticks(y, [LINE_NAMES.get(n, n) for n in rows.index])
    axis.set_xlabel("Median absolute error of the next train (s)")
    axis.set_xlim(0, None)
    axis.set_title("How far off the next train is: timetable, TfL and the correction", loc="left")
    axis.legend(frameon=False, loc="lower right")
    axis.spines[["top", "right"]].set_visible(False)
    axis.grid(axis="x", color=GRID)
    axis.set_axisbelow(True)
    figure.tight_layout()
    figure.savefig(out_path, dpi=200)
    pyp.close(figure)