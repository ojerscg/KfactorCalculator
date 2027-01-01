import math
import os
import sys
import tkinter as tk
from tkinter import ttk


def resource_path(name):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)


def enable_windows_dpi():
    if sys.platform != "win32":
        return
    try:
        from ctypes import windll

        windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            from ctypes import windll

            windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def calculate(thickness, radius, angle):
    """Return the original calculator results for T, R, and A."""
    t = float(thickness)
    r = float(radius)
    a = float(angle)

    if a > 360:
        raise ValueError("Angle cannot exceed 360 degrees.")

    s = r + t
    f = math.tan(math.radians(a / 2))
    length_factor = 0.35 * t
    if t > 0.059:
        length_factor = 0.45 * t
    j = 2 * s * f - a * 0.0174533 * (r + length_factor)
    k = t * f
    d = f * s - s
    if d < 0.001:
        d = 0

    j = round(j, 3)
    k = round(k, 3)
    d = round(d, 3)

    if r > 0.25:
        c = a * 0.0027777777777778
        d = (r + (t / 2)) * (2 * math.pi) * c
        d = round(d, 3)
        return {
            "mode": "large_radius",
            "results": [("D", d), ("T", round(t, 3)), ("R", round(r, 3))],
        }

    return {
        "mode": "standard",
        "results": [("K", j), ("Z", k), ("S", d)],
    }


class SheetMetalCalculatorApp:
    BG = "#12181F"
    PANEL = "#1B242E"
    PANEL_ALT = "#222D39"
    BORDER = "#314152"
    TEXT = "#F4F0E6"
    MUTED = "#9AABBA"
    ACCENT = "#D08A3A"
    ACCENT_HOVER = "#E09A4A"
    GOOD = "#7DCEA0"
    ERROR = "#E07A6A"
    INPUT_BG = "#10161C"
    CARD = "#172029"

    def __init__(self, root):
        self.root = root
        self.root.title("Sheet Metal Calculator")
        self.root.configure(bg=self.BG)
        self.root.minsize(920, 640)
        self.root.geometry("980x680")
        self._set_window_icon()

        self.thickness_var = tk.StringVar()
        self.radius_var = tk.StringVar()
        self.angle_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Enter thickness, inside radius, and angle.")
        self.mode_var = tk.StringVar(value="Waiting for inputs")
        self.result_vars = {
            "left_label": tk.StringVar(value="K"),
            "left_value": tk.StringVar(value="—"),
            "mid_label": tk.StringVar(value="Z"),
            "mid_value": tk.StringVar(value="—"),
            "right_label": tk.StringVar(value="S"),
            "right_value": tk.StringVar(value="—"),
        }

        self._build_style()
        self._build_layout()
        self._bind_events()
        self.thickness_entry.focus_set()
        self.draw_bend()

    def _set_window_icon(self):
        icon = resource_path("calculatoricon.ico")
        if os.path.exists(icon):
            try:
                self.root.iconbitmap(icon)
            except tk.TclError:
                pass

    def _build_style(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TFrame", background=self.BG)
        style.configure("Panel.TFrame", background=self.PANEL)
        style.configure(
            "Accent.TButton",
            background=self.ACCENT,
            foreground="#1A1208",
            borderwidth=0,
            focusthickness=0,
            padding=(18, 10),
            font=("Segoe UI Semibold", 11),
        )
        style.map(
            "Accent.TButton",
            background=[("active", self.ACCENT_HOVER), ("pressed", "#B8772E")],
        )
        style.configure(
            "Ghost.TButton",
            background=self.PANEL_ALT,
            foreground=self.TEXT,
            borderwidth=0,
            focusthickness=0,
            padding=(18, 10),
            font=("Segoe UI", 11),
        )
        style.map(
            "Ghost.TButton",
            background=[("active", "#2C3A49"), ("pressed", "#243140")],
        )

    def _build_layout(self):
        header = tk.Frame(self.root, bg=self.BG)
        header.pack(fill="x", padx=28, pady=(22, 8))

        title_block = tk.Frame(header, bg=self.BG)
        title_block.pack(side="left")
        tk.Label(
            title_block,
            text="SHEET METAL CALCULATOR",
            bg=self.BG,
            fg=self.TEXT,
            font=("Segoe UI Semibold", 22),
        ).pack(anchor="w")
        tk.Label(
            title_block,
            text="Bend allowance values for thickness, inside radius, and angle",
            bg=self.BG,
            fg=self.MUTED,
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(2, 0))

        tk.Label(
            header,
            text="Chase Ojers",
            bg=self.BG,
            fg=self.ACCENT,
            font=("Segoe UI Semibold", 11),
        ).pack(side="right", pady=(8, 0))

        body = tk.Frame(self.root, bg=self.BG)
        body.pack(fill="both", expand=True, padx=28, pady=(8, 12))
        body.columnconfigure(0, weight=5)
        body.columnconfigure(1, weight=6)
        body.rowconfigure(0, weight=1)

        self._build_input_panel(body)
        self._build_result_panel(body)

        footer = tk.Frame(self.root, bg=self.BG)
        footer.pack(fill="x", padx=28, pady=(0, 18))
        self.status_label = tk.Label(
            footer,
            textvariable=self.status_var,
            bg=self.BG,
            fg=self.MUTED,
            font=("Segoe UI", 10),
            anchor="w",
        )
        self.status_label.pack(fill="x")

    def _build_input_panel(self, parent):
        panel = tk.Frame(parent, bg=self.PANEL, highlightbackground=self.BORDER, highlightthickness=1)
        panel.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        inner = tk.Frame(panel, bg=self.PANEL)
        inner.pack(fill="both", expand=True, padx=22, pady=20)

        tk.Label(
            inner,
            text="INPUTS",
            bg=self.PANEL,
            fg=self.ACCENT,
            font=("Segoe UI Semibold", 10),
        ).pack(anchor="w")
        tk.Label(
            inner,
            text="Use the same units for thickness and radius.",
            bg=self.PANEL,
            fg=self.MUTED,
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(2, 16))

        self.thickness_entry = self._labeled_entry(inner, "Material Thickness (T)", self.thickness_var)
        self.radius_entry = self._labeled_entry(inner, "Inside Radius (R)", self.radius_var)
        self.angle_entry = self._labeled_entry(inner, "Angle (A)", self.angle_var, suffix="degrees")

        buttons = tk.Frame(inner, bg=self.PANEL)
        buttons.pack(fill="x", pady=(18, 8))
        ttk.Button(buttons, text="Calculate", style="Accent.TButton", command=self.calculate_from_form).pack(
            side="left"
        )
        ttk.Button(buttons, text="Clear", style="Ghost.TButton", command=self.clear_form).pack(
            side="left", padx=(10, 0)
        )

        hint = tk.Label(
            inner,
            text="Press Enter to move to the next field. When every field is filled, Enter calculates. Radius above 0.25 switches the result set to D, T, and R.",
            bg=self.PANEL,
            fg=self.MUTED,
            font=("Segoe UI", 9),
            wraplength=340,
            justify="left",
        )
        hint.pack(anchor="w", pady=(10, 0))

    def _labeled_entry(self, parent, label, variable, suffix=None):
        wrap = tk.Frame(parent, bg=self.PANEL)
        wrap.pack(fill="x", pady=(0, 12))
        tk.Label(
            wrap,
            text=label,
            bg=self.PANEL,
            fg=self.TEXT,
            font=("Segoe UI", 10),
        ).pack(anchor="w")

        row = tk.Frame(wrap, bg=self.INPUT_BG, highlightbackground=self.BORDER, highlightthickness=1)
        row.pack(fill="x", pady=(6, 0))
        entry = tk.Entry(
            row,
            textvariable=variable,
            bg=self.INPUT_BG,
            fg=self.TEXT,
            insertbackground=self.TEXT,
            relief="flat",
            font=("Segoe UI", 14),
            highlightthickness=0,
        )
        entry.pack(side="left", fill="x", expand=True, padx=12, pady=8)
        if suffix:
            tk.Label(
                row,
                text=suffix,
                bg=self.INPUT_BG,
                fg=self.MUTED,
                font=("Segoe UI", 9),
            ).pack(side="right", padx=(0, 12))
        return entry

    def _build_result_panel(self, parent):
        panel = tk.Frame(parent, bg=self.PANEL, highlightbackground=self.BORDER, highlightthickness=1)
        panel.grid(row=0, column=1, sticky="nsew")

        inner = tk.Frame(panel, bg=self.PANEL)
        inner.pack(fill="both", expand=True, padx=22, pady=20)

        top = tk.Frame(inner, bg=self.PANEL)
        top.pack(fill="x")
        tk.Label(
            top,
            text="RESULTS",
            bg=self.PANEL,
            fg=self.ACCENT,
            font=("Segoe UI Semibold", 10),
        ).pack(side="left")
        tk.Label(
            top,
            textvariable=self.mode_var,
            bg=self.PANEL,
            fg=self.MUTED,
            font=("Segoe UI", 9),
        ).pack(side="right")

        cards = tk.Frame(inner, bg=self.PANEL)
        cards.pack(fill="x", pady=(14, 16))
        cards.columnconfigure((0, 1, 2), weight=1)

        self._result_card(cards, 0, "left_label", "left_value")
        self._result_card(cards, 1, "mid_label", "mid_value")
        self._result_card(cards, 2, "right_label", "right_value")

        self.canvas = tk.Canvas(
            inner,
            bg=self.CARD,
            highlightthickness=0,
            height=280,
        )
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda _event: self.draw_bend())

    def _result_card(self, parent, column, label_key, value_key):
        card = tk.Frame(parent, bg=self.CARD, highlightbackground=self.BORDER, highlightthickness=1)
        card.grid(row=0, column=column, sticky="nsew", padx=(0 if column == 0 else 8, 0))
        tk.Label(
            card,
            textvariable=self.result_vars[label_key],
            bg=self.CARD,
            fg=self.MUTED,
            font=("Segoe UI Semibold", 10),
        ).pack(anchor="w", padx=14, pady=(12, 0))
        tk.Label(
            card,
            textvariable=self.result_vars[value_key],
            bg=self.CARD,
            fg=self.TEXT,
            font=("Segoe UI Semibold", 26),
        ).pack(anchor="w", padx=14, pady=(0, 12))

    def _bind_events(self):
        self.thickness_entry.bind("<Return>", lambda _event: self._on_enter(self.thickness_entry))
        self.radius_entry.bind("<Return>", lambda _event: self._on_enter(self.radius_entry))
        self.angle_entry.bind("<Return>", lambda _event: self._on_enter(self.angle_entry))
        for entry in (self.thickness_entry, self.radius_entry, self.angle_entry):
            entry.bind("<KeyRelease>", lambda _event: self.draw_bend())
        self.root.bind("<Escape>", lambda _event: self.clear_form())

    def _input_entries(self):
        return (self.thickness_entry, self.radius_entry, self.angle_entry)

    def _all_fields_filled(self):
        return all(entry.get().strip() for entry in self._input_entries())

    def _focus_entry(self, entry):
        entry.focus_set()
        entry.icursor("end")
        entry.selection_range(0, "end")

    def _on_enter(self, current_entry):
        if not current_entry.get().strip():
            self._show_error("Fill in this field, then press Enter.")
            self._focus_entry(current_entry)
            return "break"

        if self._all_fields_filled():
            self.calculate_from_form()
            return "break"

        entries = self._input_entries()
        start = entries.index(current_entry)
        for entry in entries[start + 1 :] + entries[:start]:
            if not entry.get().strip():
                self.status_var.set("Enter the next value, then press Enter.")
                self.status_label.configure(fg=self.MUTED)
                self._focus_entry(entry)
                return "break"

        self._focus_entry(entries[(start + 1) % len(entries)])
        return "break"

    def _parse_optional_float(self, value):
        text = value.strip()
        if not text:
            return None
        return float(text)

    def calculate_from_form(self):
        try:
            thickness = float(self.thickness_var.get().strip())
            radius = float(self.radius_var.get().strip())
            angle = float(self.angle_var.get().strip())
        except ValueError:
            self._show_error("Please enter valid numeric values.")
            return

        try:
            outcome = calculate(thickness, radius, angle)
        except ValueError as exc:
            self._show_error(str(exc))
            return
        except Exception:
            self._show_error("Those values could not be calculated. Check the angle and try again.")
            return

        labels = [item[0] for item in outcome["results"]]
        values = [f"{item[1]:.3f}" for item in outcome["results"]]
        self.result_vars["left_label"].set(labels[0])
        self.result_vars["mid_label"].set(labels[1])
        self.result_vars["right_label"].set(labels[2])
        self.result_vars["left_value"].set(values[0])
        self.result_vars["mid_value"].set(values[1])
        self.result_vars["right_value"].set(values[2])

        if outcome["mode"] == "large_radius":
            self.mode_var.set("Large radius  ·  R > 0.25")
        else:
            self.mode_var.set("Standard bend  ·  R ≤ 0.25")

        self.status_var.set("Calculation complete. Change the inputs and press Enter to calculate again.")
        self.status_label.configure(fg=self.GOOD)
        self.draw_bend()
        self._focus_entry(self.thickness_entry)

    def clear_form(self):
        self.thickness_var.set("")
        self.radius_var.set("")
        self.angle_var.set("")
        self.result_vars["left_label"].set("K")
        self.result_vars["mid_label"].set("Z")
        self.result_vars["right_label"].set("S")
        self.result_vars["left_value"].set("—")
        self.result_vars["mid_value"].set("—")
        self.result_vars["right_value"].set("—")
        self.mode_var.set("Waiting for inputs")
        self.status_var.set("Enter thickness, inside radius, and angle.")
        self.status_label.configure(fg=self.MUTED)
        self.thickness_entry.focus_set()
        self.draw_bend()

    def _show_error(self, message):
        self.status_var.set(message)
        self.status_label.configure(fg=self.ERROR)

    def draw_bend(self):
        canvas = self.canvas
        canvas.delete("all")
        width = max(canvas.winfo_width(), 420)
        height = max(canvas.winfo_height(), 240)

        canvas.create_rectangle(0, 0, width, height, fill=self.CARD, outline="")
        canvas.create_text(
            18,
            18,
            text="BEND PREVIEW",
            fill=self.MUTED,
            font=("Segoe UI Semibold", 9),
            anchor="nw",
        )

        try:
            thickness = self._parse_optional_float(self.thickness_var.get())
            radius = self._parse_optional_float(self.radius_var.get())
            angle = self._parse_optional_float(self.angle_var.get())
        except ValueError:
            thickness = radius = angle = None

        preview_angle = 90 if angle is None else max(8, min(angle, 180))
        preview_radius = 58 if radius is None else max(28, min(36 + radius * 80, 110))
        preview_thickness = 18 if thickness is None else max(14, min(14 + thickness * 55, 30))

        origin_x = width * 0.34
        origin_y = height * 0.58
        flange = min(width * 0.36, height * 0.40)
        rad = math.radians(preview_angle)
        inner_r = preview_radius
        outer_r = preview_radius + preview_thickness
        cx = origin_x
        cy = origin_y - inner_r
        steel = "#8FA4B5"
        edge = "#D7E0E7"

        canvas.create_polygon(
            origin_x - flange,
            origin_y,
            origin_x,
            origin_y,
            origin_x,
            origin_y + preview_thickness,
            origin_x - flange,
            origin_y + preview_thickness,
            fill=steel,
            outline=edge,
        )

        bend_end_x = cx + math.sin(rad) * inner_r
        bend_end_y = cy + math.cos(rad) * inner_r
        dir_x = math.cos(rad)
        dir_y = -math.sin(rad)
        norm_x = math.sin(rad)
        norm_y = math.cos(rad)
        p1 = (bend_end_x, bend_end_y)
        p2 = (bend_end_x + dir_x * flange, bend_end_y + dir_y * flange)
        p3 = (p2[0] + norm_x * preview_thickness, p2[1] + norm_y * preview_thickness)
        p4 = (p1[0] + norm_x * preview_thickness, p1[1] + norm_y * preview_thickness)
        canvas.create_polygon(*p1, *p2, *p3, *p4, fill=steel, outline=edge)

        steps = max(12, int(preview_angle))
        outer_pts = []
        inner_pts = []
        for i in range(steps + 1):
            theta = rad * i / steps
            outer_pts.extend(
                (cx + math.sin(theta) * outer_r, cy + math.cos(theta) * outer_r)
            )
            inner_pts.extend(
                (cx + math.sin(theta) * inner_r, cy + math.cos(theta) * inner_r)
            )
        inner_pairs = list(zip(inner_pts[0::2], inner_pts[1::2]))
        bend_pts = outer_pts + [coord for point in reversed(inner_pairs) for coord in point]
        canvas.create_polygon(*bend_pts, fill=steel, outline=edge)
        canvas.create_line(*inner_pts, fill="#F4F0E6", width=2, smooth=True)
        canvas.create_line(*outer_pts, fill=self.ACCENT, width=2, smooth=True)

        t_text = "T" if thickness is None else f"T  {thickness:g}"
        r_text = "R" if radius is None else f"R  {radius:g}"
        a_text = "A" if angle is None else f"A  {angle:g}°"
        canvas.create_text(22, height - 28, text=t_text, fill=self.TEXT, font=("Segoe UI", 10), anchor="sw")
        canvas.create_text(width * 0.38, height - 28, text=r_text, fill=self.TEXT, font=("Segoe UI", 10), anchor="sw")
        canvas.create_text(width * 0.68, height - 28, text=a_text, fill=self.TEXT, font=("Segoe UI", 10), anchor="sw")
        canvas.create_text(
            width - 18,
            18,
            text="Preview only",
            fill=self.MUTED,
            font=("Segoe UI", 8),
            anchor="ne",
        )


def main():
    enable_windows_dpi()
    root = tk.Tk()
    SheetMetalCalculatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
