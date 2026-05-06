import tkinter as tk
from tkinter import messagebox, font
import json
import os
from datetime import datetime

# ─── Config ───────────────────────────────────────────────────────────────────
DATA_FILE = "todos.json"

COLORS = {
    "bg":           "#0f0f11",
    "surface":      "#1a1a1f",
    "surface2":     "#242429",
    "accent":       "#6c63ff",
    "accent_hover": "#8178ff",
    "danger":       "#ff4f6d",
    "success":      "#3ecf8e",
    "text":         "#f0f0f5",
    "text_dim":     "#888897",
    "border":       "#2e2e38",
    "done_bg":      "#141418",
    "done_text":    "#55555f",
}

# ─── Data Layer ───────────────────────────────────────────────────────────────

def load_todos():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []
    return []

def save_todos(todos):
    with open(DATA_FILE, "w") as f:
        json.dump(todos, f, indent=2)

# ─── Main App ─────────────────────────────────────────────────────────────────

class TodoApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("todo-app")
        self.geometry("560x700")
        self.minsize(420, 500)
        self.configure(bg=COLORS["bg"])
        self.resizable(True, True)

        self.todos = load_todos()
        self.filter_mode = tk.StringVar(value="all")

        self._setup_fonts()
        self._build_ui()
        self._refresh_list()

    # ── Fonts ──────────────────────────────────────────────────────────────────

    def _setup_fonts(self):
        self.font_title  = font.Font(family="Helvetica Neue", size=22, weight="bold")
        self.font_sub    = font.Font(family="Helvetica Neue", size=10)
        self.font_input  = font.Font(family="Helvetica Neue", size=13)
        self.font_item   = font.Font(family="Helvetica Neue", size=12)
        self.font_done   = font.Font(family="Helvetica Neue", size=12, overstrike=True)
        self.font_meta   = font.Font(family="Helvetica Neue", size=9)
        self.font_btn    = font.Font(family="Helvetica Neue", size=10, weight="bold")
        self.font_filter = font.Font(family="Helvetica Neue", size=9, weight="bold")
        self.font_count  = font.Font(family="Helvetica Neue", size=10)

    # ── UI Builder ─────────────────────────────────────────────────────────────

    def _build_ui(self):
        # ── Header
        header = tk.Frame(self, bg=COLORS["bg"], pady=28)
        header.pack(fill="x", padx=30)

        tk.Label(header, text="todo-app", font=self.font_title,
                 bg=COLORS["bg"], fg=COLORS["text"]).pack(anchor="w")
        self.lbl_subtitle = tk.Label(header, text="", font=self.font_sub,
                                     bg=COLORS["bg"], fg=COLORS["text_dim"])
        self.lbl_subtitle.pack(anchor="w", pady=(2, 0))

        # ── Input row
        input_frame = tk.Frame(self, bg=COLORS["bg"])
        input_frame.pack(fill="x", padx=30, pady=(0, 16))

        entry_bg = tk.Frame(input_frame, bg=COLORS["surface2"],
                            highlightbackground=COLORS["border"],
                            highlightthickness=1)
        entry_bg.pack(side="left", fill="x", expand=True)

        self.entry = tk.Entry(entry_bg, font=self.font_input,
                              bg=COLORS["surface2"], fg=COLORS["text"],
                              insertbackground=COLORS["accent"],
                              relief="flat", bd=10,
                              highlightthickness=0)
        self.entry.pack(fill="x", expand=True, ipady=8, padx=2)
        self.entry.bind("<Return>", lambda e: self._add_todo())
        self.entry.bind("<FocusIn>",  lambda e: entry_bg.config(highlightbackground=COLORS["accent"]))
        self.entry.bind("<FocusOut>", lambda e: entry_bg.config(highlightbackground=COLORS["border"]))

        add_btn = tk.Button(input_frame, text="  Add  ",
                            font=self.font_btn,
                            bg=COLORS["accent"], fg=COLORS["text"],
                            activebackground=COLORS["accent_hover"],
                            activeforeground=COLORS["text"],
                            relief="flat", bd=0, cursor="hand2",
                            padx=14, pady=9,
                            command=self._add_todo)
        add_btn.pack(side="left", padx=(8, 0))
        self._hover(add_btn, COLORS["accent"], COLORS["accent_hover"])

        # ── Filter bar
        filter_bar = tk.Frame(self, bg=COLORS["bg"])
        filter_bar.pack(fill="x", padx=30, pady=(0, 10))

        for label, value in [("All", "all"), ("Active", "active"), ("Done", "done")]:
            btn = tk.Radiobutton(filter_bar, text=label,
                                 variable=self.filter_mode, value=value,
                                 font=self.font_filter,
                                 bg=COLORS["bg"], fg=COLORS["text_dim"],
                                 activebackground=COLORS["bg"],
                                 activeforeground=COLORS["text"],
                                 selectcolor=COLORS["bg"],
                                 indicatoron=False,
                                 relief="flat", bd=0,
                                 padx=12, pady=5,
                                 cursor="hand2",
                                 command=self._refresh_list)
            btn.pack(side="left", padx=(0, 4))
            self._style_filter_btn(btn, value)

        # Clear done — right side
        self.btn_clear = tk.Button(filter_bar, text="Clear done",
                                   font=self.font_filter,
                                   bg=COLORS["bg"], fg=COLORS["danger"],
                                   activebackground=COLORS["bg"],
                                   activeforeground=COLORS["danger"],
                                   relief="flat", bd=0, cursor="hand2",
                                   padx=8, pady=5,
                                   command=self._clear_done)
        self.btn_clear.pack(side="right")

        # ── Divider
        tk.Frame(self, bg=COLORS["border"], height=1).pack(fill="x", padx=30)

        # ── Scrollable list
        list_outer = tk.Frame(self, bg=COLORS["bg"])
        list_outer.pack(fill="both", expand=True, padx=20, pady=8)

        canvas = tk.Canvas(list_outer, bg=COLORS["bg"],
                           highlightthickness=0, bd=0)
        scrollbar = tk.Scrollbar(list_outer, orient="vertical",
                                 command=canvas.yview,
                                 bg=COLORS["surface"], troughcolor=COLORS["bg"],
                                 activebackground=COLORS["accent"])
        self.scroll_frame = tk.Frame(canvas, bg=COLORS["bg"])

        self.scroll_frame.bind("<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        canvas.bind_all("<MouseWheel>",
            lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

        self.canvas = canvas

        # ── Footer
        footer = tk.Frame(self, bg=COLORS["bg"], pady=12)
        footer.pack(fill="x", padx=30)
        self.lbl_count = tk.Label(footer, text="", font=self.font_count,
                                  bg=COLORS["bg"], fg=COLORS["text_dim"])
        self.lbl_count.pack(anchor="w")

    # ── Helpers ────────────────────────────────────────────────────────────────

    def _hover(self, widget, normal, hover):
        widget.bind("<Enter>", lambda e: widget.config(bg=hover))
        widget.bind("<Leave>", lambda e: widget.config(bg=normal))

    def _style_filter_btn(self, btn, value):
        def update(*_):
            if self.filter_mode.get() == value:
                btn.config(fg=COLORS["accent"],
                           font=font.Font(family="Helvetica Neue", size=9, weight="bold"))
            else:
                btn.config(fg=COLORS["text_dim"],
                           font=self.font_filter)
        self.filter_mode.trace_add("write", update)
        update()

    # ── CRUD ───────────────────────────────────────────────────────────────────

    def _add_todo(self):
        text = self.entry.get().strip()
        if not text:
            self.entry.focus()
            return
        todo = {
            "id":      datetime.now().isoformat(),
            "text":    text,
            "done":    False,
            "created": datetime.now().strftime("%b %d, %Y · %H:%M"),
        }
        self.todos.insert(0, todo)
        save_todos(self.todos)
        self.entry.delete(0, "end")
        self._refresh_list()

    def _toggle_done(self, todo_id):
        for t in self.todos:
            if t["id"] == todo_id:
                t["done"] = not t["done"]
        save_todos(self.todos)
        self._refresh_list()

    def _delete_todo(self, todo_id):
        self.todos = [t for t in self.todos if t["id"] != todo_id]
        save_todos(self.todos)
        self._refresh_list()

    def _clear_done(self):
        done_count = sum(1 for t in self.todos if t["done"])
        if done_count == 0:
            return
        if messagebox.askyesno("Clear done",
                                f"Remove {done_count} completed task{'s' if done_count > 1 else ''}?"):
            self.todos = [t for t in self.todos if not t["done"]]
            save_todos(self.todos)
            self._refresh_list()

    # ── List Render ────────────────────────────────────────────────────────────

    def _refresh_list(self):
        for w in self.scroll_frame.winfo_children():
            w.destroy()

        mode = self.filter_mode.get()
        if mode == "active":
            visible = [t for t in self.todos if not t["done"]]
        elif mode == "done":
            visible = [t for t in self.todos if t["done"]]
        else:
            visible = self.todos

        total  = len(self.todos)
        active = sum(1 for t in self.todos if not t["done"])
        done   = total - active

        self.lbl_subtitle.config(text=f"{active} remaining · {done} completed")
        self.lbl_count.config(text=f"Showing {len(visible)} of {total} tasks")

        if not visible:
            msg = {
                "all":    "No tasks yet — add one above ↑",
                "active": "Nothing left to do 🎉",
                "done":   "No completed tasks yet",
            }[mode]
            tk.Label(self.scroll_frame, text=msg,
                     font=self.font_meta,
                     bg=COLORS["bg"], fg=COLORS["text_dim"],
                     pady=40).pack()
            return

        for todo in visible:
            self._render_item(todo)

        self.canvas.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _render_item(self, todo):
        is_done = todo["done"]
        item_bg = COLORS["done_bg"] if is_done else COLORS["surface"]

        card = tk.Frame(self.scroll_frame, bg=item_bg,
                        highlightbackground=COLORS["border"],
                        highlightthickness=1)
        card.pack(fill="x", padx=10, pady=4)

        inner = tk.Frame(card, bg=item_bg, padx=14, pady=10)
        inner.pack(fill="x")

        # Checkbox
        check_var = tk.BooleanVar(value=is_done)
        chk_color = COLORS["success"] if is_done else COLORS["surface2"]
        chk_text  = "✓" if is_done else " "

        chk_btn = tk.Button(inner, text=chk_text,
                            font=font.Font(family="Helvetica Neue", size=9, weight="bold"),
                            bg=chk_color, fg=COLORS["bg"] if is_done else COLORS["surface2"],
                            activebackground=chk_color,
                            relief="flat", bd=0, cursor="hand2",
                            width=2, height=1,
                            command=lambda tid=todo["id"]: self._toggle_done(tid))
        chk_btn.pack(side="left", padx=(0, 10))

        # Text + meta
        text_frame = tk.Frame(inner, bg=item_bg)
        text_frame.pack(side="left", fill="x", expand=True)

        txt_color = COLORS["done_text"] if is_done else COLORS["text"]
        txt_font  = self.font_done if is_done else self.font_item
        tk.Label(text_frame, text=todo["text"],
                 font=txt_font, bg=item_bg, fg=txt_color,
                 anchor="w", justify="left",
                 wraplength=340).pack(anchor="w")

        tk.Label(text_frame, text=todo.get("created", ""),
                 font=self.font_meta, bg=item_bg,
                 fg=COLORS["done_text"] if is_done else COLORS["text_dim"],
                 anchor="w").pack(anchor="w", pady=(2, 0))

        # Delete
        del_btn = tk.Button(inner, text="✕",
                            font=font.Font(family="Helvetica Neue", size=10),
                            bg=item_bg, fg=COLORS["text_dim"],
                            activebackground=item_bg,
                            activeforeground=COLORS["danger"],
                            relief="flat", bd=0, cursor="hand2",
                            command=lambda tid=todo["id"]: self._delete_todo(tid))
        del_btn.pack(side="right", padx=(8, 0))

        # Hover effect on card
        def on_enter(e):
            if not is_done:
                card.config(highlightbackground=COLORS["accent"])
        def on_leave(e):
            card.config(highlightbackground=COLORS["border"])

        for w in [card, inner, text_frame]:
            w.bind("<Enter>", on_enter)
            w.bind("<Leave>", on_leave)

# ─── Entry Point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app = TodoApp()
    app.mainloop()
