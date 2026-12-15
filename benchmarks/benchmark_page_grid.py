"""Compare visible-page lookup with a full scan, excluding PDF rendering and I/O."""

import json
import platform
from statistics import median
from time import perf_counter_ns

from PySide6.QtWidgets import QApplication, QListWidgetItem

from local_pdf_toolkit.ui.page_organizer import PageGrid


def full_scan(grid):
    bounds = grid.viewport().rect()
    rows = []
    for row in range(grid.count()):
        if grid.visualItemRect(grid.item(row)).intersects(bounds):
            rows.append(row)
    return rows


def measure(lookup):
    samples = []
    for _ in range(11):
        start = perf_counter_ns()
        lookup()
        samples.append((perf_counter_ns() - start) / 1000)
    return median(samples)


def main():
    app = QApplication([])
    grid = PageGrid()
    grid.show()
    results = []
    for count in (20, 100, 10000):
        grid.clear()
        for row in range(count):
            grid.addItem(QListWidgetItem(f"{row + 1} · example.pdf\nSource page {row + 1}"))
        for width in (360, 896):
            grid.resize(width, 620)
            app.processEvents()
            grid.doItemsLayout()
            bar = grid.verticalScrollBar()
            for position in (0, bar.maximum() // 2, bar.maximum()):
                bar.setValue(position)
                app.processEvents()
                if list(grid.visible_rows()) != full_scan(grid):
                    raise RuntimeError(f"Visible rows differ at {count}, {width}, {position}")
                results.append(
                    {
                        "pages": count,
                        "width": width,
                        "scroll": position,
                        "full_us": measure(lambda: full_scan(grid)),
                        "viewport_us": measure(lambda: list(grid.visible_rows())),
                    }
                )
    print(json.dumps({"platform": platform.platform(), "medians": results}, indent=2))
    grid.close()


if __name__ == "__main__":
    main()
