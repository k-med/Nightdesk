"""Keep native tab hit targets and draw only in unused space."""

from kitty.tab_bar import as_rgb, draw_tab_with_powerline


def draw_tab(data, screen, tab, before, width, index, last, extra):
    end = draw_tab_with_powerline(data, screen, tab, before, width, index, last, extra)
    if not last or extra.for_layout:
        return end

    # ASCII labels keep the cell count independent of the selected font.
    cursor = screen.cursor
    groups = ("G Codex", "Y Files", "A Side A", "L Workspace", "Z Zoom", "T Tab")
    for n in range(len(groups), -1, -1):
        hints = "   ".join(groups[:n])
        prefix = f"Ctrl+Shift   {hints}   " if n else "Ctrl+Shift+"
        guide = "Space Keys"
        start = screen.columns - len(prefix + guide) - 2
        if start >= cursor.x:
            cursor.x = start
            cursor.bold = cursor.italic = False
            cursor.bg = as_rgb(int(data.default_bg))
            cursor.fg = as_rgb(0xA19FB5)
            screen.draw(prefix)
            cursor.fg = as_rgb(0xA7D8B0)
            screen.draw(guide)
            break
    return end
