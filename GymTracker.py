"""
QuickFit - Dashboard style (Sidebar + Content)
Features:
- Soft-pink theme (Option C)
- Start screen: choose Weight / Cardio
- Weight: sidebar list (defaults + custom)
  - Search, Favorites, Recently Used
  - Add custom exercise
- Exercise detail: big name on left, previous shown, dynamic sets added by "Add Set"
  - Each set has weight (Kg), reps, delete (X)
  - Add Set button moves to bottom
  - FINISH button top-right saves session to JSON:
      updates last_weight, last_reps, history (list), usage_count
- Cardio: simple form (duration, distance), Save/Finish
- Storage in single JSON: exercise_data.json
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime
import json
import os

# -------------------------
# Constants & Defaults
# -------------------------
DATA_FILE = "exercise_data.json"

BG = "#FAE6EC"       # soft pink background
CARD = "#FFFFFF"     # white card
INPUT_BG = "#f6eef0"
TEXT = "#333333"
ACCENT = "#E4A5B0"
ACCENT_DARK = "#c17f88"
BTN_FG = "white"

DEFAULT_WEIGHT_EXERCISES = [
    "Bench Press", "Incline Bench", "Chest Fly", "Dumbbell Press",
    "Lats Pull Down", "Seated Row", "Shoulder Press",
    "Bicep Curl", "Hammer Curl", "Tricep Extension",
    "Squat", "Deadlift", "Leg Press", "Leg Extension",
    "Leg Curl", "Calf Raise"
]

# -------------------------
# Storage
# -------------------------
class Storage:                                    #oop ( load & save JSON (data base mini))
    @staticmethod
    def load():  
        if not os.path.exists(DATA_FILE):         #Pengkondisian jika file tidak ada  #ngecek data ada atau tidak
            empty = {
                "exercise_history": {},           # Array of exercise history
                "custom_exercises": []            # list of strings                                                            #Array of custom execise names
            }  
            Storage.save(empty)
            return empty
        with open(DATA_FILE, "r") as f:   
            return json.load(f)

    @staticmethod
    def save(data):
        with open(DATA_FILE, "w") as f:
            json.dump(data, f, indent=2)

# -------------------------
# Helper utilities
# -------------------------
def get_all_weight_exercises(data):                         # Function, menggabungkan daftar default exercise dengan daftar custom exercise dari data JSON.
    # merges default + custom
    custom = data.get("custom_exercises", [])
    combined = DEFAULT_WEIGHT_EXERCISES.copy()              # Method, membuat salinan dari list default exercise supaya tidak mengubah list aslinya ketika ditambah data baru.
    for c in custom:                                        # Perulangan untuk setiap item c (nama exercise) yang ada di list custom_exercises
        if c not in combined:
            combined.append(c)
    return combined

def ensure_history_for(data, name):
    hist = data.setdefault("exercise_history", {})
    if name not in hist:
        hist[name] = {
            "last_weight": None,
            "last_reps": None,
            "history": [],
            "favorite": False,
            "usage_count": 0
        }
    return hist[name]

# -------------------------
# Main Application
# -------------------------
class QuickFitApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("QuickFit — Dashboard")
        self.configure(bg=BG)
        self.geometry("1100x720")
        self.minsize(1000, 650)

        self.data = Storage.load()

        # Start with selection screen
        self.current_frame = None
        self.show_start_screen()

    def clear_frame(self):
        if self.current_frame:
            self.current_frame.destroy()
            self.current_frame = None

    def show_start_screen(self):
        self.clear_frame()
        self.current_frame = StartScreen(self, on_choice=self.handle_start_choice)
        self.current_frame.pack(expand=True, fill="both")

    def handle_start_choice(self, choice):
        # choice = "weight" or "cardio"
        if choice == "cardio":
            self.clear_frame()
            self.current_frame = CardioScreen(self, on_back=self.show_start_screen)
            self.current_frame.pack(expand=True, fill="both")
        else:
            self.clear_frame()
            self.current_frame = WeightDashboard(self, self.data, on_back=self.show_start_screen, on_save=self.save_and_refresh)
            self.current_frame.pack(expand=True, fill="both")

    def save_and_refresh(self, updated_data=None):
        # Called when exercise saved or data changed
        if updated_data:
            self.data = updated_data
        Storage.save(self.data)

# -------------------------
# Start Screen
# -------------------------
class StartScreen(tk.Frame):
    def __init__(self, master, on_choice):
        super().__init__(master, bg=BG)
        self.on_choice = on_choice
        self._build_ui()

    def _build_ui(self):
        card = tk.Frame(self, bg=CARD, bd=0)
        card.place(relx=0.5, rely=0.5, anchor="center", width=620, height=360)

        title = tk.Label(card, text="QuickFit", bg=CARD, fg=ACCENT_DARK, font=("Segoe UI", 26, "bold"))
        title.pack(pady=(18, 6))

        subtitle = tk.Label(card, text="Choose exercise type", bg=CARD, fg=TEXT, font=("Segoe UI", 12))
        subtitle.pack(pady=(0, 18))

        btn_frame = tk.Frame(card, bg=CARD)
        btn_frame.pack()

        weight_btn = tk.Button(btn_frame, text="Weight Training", bg=ACCENT, fg=BTN_FG,
                               font=("Segoe UI", 12, "bold"), width=18,
                               command=lambda: self.on_choice("weight"))
        weight_btn.grid(row=0, column=0, padx=12, pady=6)

        cardio_btn = tk.Button(btn_frame, text="Cardio", bg=ACCENT_DARK, fg=BTN_FG,
                               font=("Segoe UI", 12, "bold"), width=18,
                               command=lambda: self.on_choice("cardio"))
        cardio_btn.grid(row=0, column=1, padx=12, pady=6)

        info = tk.Label(card, text="Tip: add custom exercises from the Weight dashboard.", bg=CARD, fg="#666666", font=("Segoe UI", 10))
        info.pack(pady=(12, 0))

# -------------------------
# Cardio Screen (simple)
# -------------------------
class CardioScreen(tk.Frame):
    def __init__(self, master, on_back):
        super().__init__(master, bg=BG)
        self.on_back = on_back
        self.data = master.data
        self._build_ui()

    def _build_ui(self):
        # Centered card
        card = tk.Frame(self, bg=CARD)
        card.place(relx=0.5, rely=0.5, anchor="center", width=900, height=480)

        header = tk.Frame(card, bg=CARD)
        header.pack(fill="x", pady=10, padx=12)
        tk.Label(header, text="Cardio Session", bg=CARD, fg=ACCENT_DARK,
                 font=("Segoe UI", 20, "bold")).pack(side="left")
        tk.Button(header, text="Back", command=self.on_back, bg=ACCENT, fg=BTN_FG).pack(side="right")

        body = tk.Frame(card, bg=CARD)
        body.pack(padx=16, pady=6, fill="both", expand=True)

        form = tk.Frame(body, bg=CARD)
        form.pack(side="left", padx=(0,12), pady=6, anchor="n")

        tk.Label(form, text="Exercise Name:", bg=CARD, font=("Segoe UI", 11)).grid(row=0, column=0, sticky="w", pady=6)
        self.name_var = tk.StringVar()                                                                                          #Variabel untuk menyimpan nama latihan
        tk.Entry(form, textvariable=self.name_var, width=40).grid(row=0, column=1, pady=6, padx=8)

        tk.Label(form, text="Duration (min):", bg=CARD, font=("Segoe UI", 11)).grid(row=1, column=0, sticky="w", pady=6)
        self.duration_var = tk.StringVar()
        tk.Entry(form, textvariable=self.duration_var, width=18).grid(row=1, column=1, sticky="w", pady=6)

        tk.Label(form, text="Distance (km):", bg=CARD, font=("Segoe UI", 11)).grid(row=2, column=0, sticky="w", pady=6)
        self.distance_var = tk.StringVar()
        tk.Entry(form, textvariable=self.distance_var, width=18).grid(row=2, column=1, sticky="w", pady=6)

        btn_frame = tk.Frame(form, bg=CARD)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=12)
        tk.Button(btn_frame, text="Save Cardio", bg=ACCENT, fg=BTN_FG, command=self.save_cardio,
                  font=("Segoe UI", 11, "bold")).pack(side="left", padx=6)
        tk.Button(btn_frame, text="Back", bg=ACCENT_DARK, fg=BTN_FG, command=self.on_back).pack(side="left", padx=6)

        # --- Previous cardio panel ---
        prev_panel = tk.Frame(body, bg=CARD)
        prev_panel.pack(side="left", fill="both", expand=True, pady=6)

        tk.Label(prev_panel, text="Previous Cardio Sessions", bg=CARD, fg=ACCENT_DARK,
                 font=("Segoe UI", 12, "bold")).pack(anchor="nw", padx=6, pady=(4,0))

        self.prev_text = tk.Text(prev_panel, height=12, width=48, bg=INPUT_BG, bd=0, wrap="word")
        self.prev_text.pack(padx=8, pady=8, fill="both", expand=True)
        self.prev_text.config(state="disabled")

        # bind update on name change so previous sessions show up as user types
        # trace_add is available in modern Tkinter/Python; fallback handled by try/except
        try:
            self.name_var.trace_add("write", lambda *args: self.update_previous())
        except AttributeError:
            self.name_var.trace("w", lambda *args: self.update_previous())

        # pre-populate if name already present
        self.update_previous()

    def update_previous(self):
        """Update previous cardio sessions display for the current name."""
        name = self.name_var.get().strip()
        lines = []
        if not name:
            lines.append("Type an exercise name to see previous cardio sessions for that exercise.")
        else:
            hist = self.data.get("exercise_history", {})
            rec = hist.get(name)
            if not rec or not rec.get("history"):
                lines.append(f"No previous cardio sessions found for '{name}'.")
            else:
                # filter only cardio entries and take most recent 5
                cardio_entries = [h for h in rec.get("history", []) if h.get("type") == "cardio"]
                if not cardio_entries:
                    lines.append(f"No previous cardio sessions found for '{name}'.")
                else:
                    # sort by date desc (if date available)
                    try:
                        cardio_entries.sort(key=lambda x: x.get("date", ""), reverse=True)
                    except Exception:
                        pass
                    lines.append(f"Last {min(5, len(cardio_entries))} cardio session(s) for '{name}':")
                    for e in cardio_entries[:5]:
                        date = e.get("date", "unknown")
                        dur = e.get("duration", "")
                        dist = e.get("distance", "")
                        lines.append(f"- {date}: duration {dur} min, distance {dist} km")

                    # also show latest summary fields if present
                    if rec.get("last_duration") is not None or rec.get("last_distance") is not None:
                        lines.append("")  # blank line
                        lines.append("Quick summary:")
                        lines.append(f"Last duration: {rec.get('last_duration', '-')}")
                        lines.append(f"Last distance: {rec.get('last_distance', '-')}")

        # write to text widget
        self.prev_text.config(state="normal")
        self.prev_text.delete("1.0", tk.END)
        self.prev_text.insert(tk.END, "\n".join(lines))
        self.prev_text.config(state="disabled")

    def save_cardio(self):
        name = self.name_var.get().strip()
        try:
            duration = float(self.duration_var.get())
            distance = float(self.distance_var.get())
        except Exception:
            messagebox.showerror("Invalid", "Duration and distance must be numbers.")
            return
        if not name:
            messagebox.showwarning("Input", "Exercise name required.")
            return

        data = self.data
        hist = data.setdefault("exercise_history", {})
        rec = hist.setdefault(name, {
            "last_weight": None,
            "last_reps": None,
            "history": [],
            "favorite": False,
            "usage_count": 0
        })

        # append cardio entry
        rec.setdefault("history", []).append({
            "type": "cardio",
            "duration": duration,
            "distance": distance,
            "date": datetime.now().isoformat()
        })
        # update quick-summary fields for cardio
        rec["last_duration"] = duration
        rec["last_distance"] = distance

        # keep other weight-related fields None to avoid confusion
        rec["last_weight"] = None
        rec["last_reps"] = None

        rec["usage_count"] = rec.get("usage_count", 0) + 1

        Storage.save(data)
        messagebox.showinfo("Saved", f"Cardio '{name}' saved.")
        # refresh previous display for immediate feedback
        self.update_previous()
        # optionally navigate back; keep behavior the same as before
        self.on_back()

# -------------------------
# Weight Dashboard (Sidebar + Content)
# -------------------------
class WeightDashboard(tk.Frame):
    def __init__(self, master, data, on_back, on_save):
        super().__init__(master, bg=BG)
        self.master = master
        self.data = data
        self.on_back = on_back
        self.on_save = on_save

        # layout: sidebar (left) + content (right)
        self.sidebar_width = 300
        self._build_ui()
        self.refresh_exercise_list()

    def _build_ui(self):
        # top bar
        top = tk.Frame(self, bg=BG)
        top.pack(fill="x", padx=12, pady=8)
        tk.Button(top, text="Back", bg=ACCENT_DARK, fg=BTN_FG,
                  command=self.on_back).pack(side="left")
        tk.Label(top, text="Weight Exercises", bg=BG, fg=TEXT,
                 font=("Segoe UI", 16, "bold")).pack(side="left", padx=12)

        # main frames
        self.side_frame = tk.Frame(self, bg=CARD, width=self.sidebar_width)
        self.side_frame.pack(side="left", fill="y", padx=(12, 6), pady=12)
        self.side_frame.pack_propagate(False)

        self.content_frame = tk.Frame(self, bg=BG)
        self.content_frame.pack(side="left", fill="both", expand=True,
                                padx=(6, 12), pady=12)

        # sidebar contents
        # search
        search_frame = tk.Frame(self.side_frame, bg=CARD)
        search_frame.pack(fill="x", pady=(8, 6), padx=10)
        tk.Label(search_frame, text="Search", bg=CARD,
                 font=("Segoe UI", 10)).pack(anchor="w")
        self.search_var = tk.StringVar()
        search_ent = tk.Entry(search_frame, textvariable=self.search_var)
        search_ent.pack(fill="x", pady=6)
        search_ent.bind("<KeyRelease>", lambda e: self.refresh_exercise_list())

        # recently used
        tk.Label(self.side_frame, text="Recently Used", bg=CARD,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=12, pady=(8, 6))
        self.recent_listbox = tk.Listbox(self.side_frame, height=4)
        self.recent_listbox.pack(fill="x", padx=12)
        self.recent_listbox.bind("<<ListboxSelect>>", self.on_recent_select)

        # favorites list
        tk.Label(self.side_frame, text="Favorites", bg=CARD,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=12, pady=(8, 6))
        self.fav_listbox = tk.Listbox(self.side_frame, height=4)
        self.fav_listbox.pack(fill="x", padx=12)
        self.fav_listbox.bind("<<ListboxSelect>>", self.on_fav_select)

        # all exercises header + add button
        fav_frame = tk.Frame(self.side_frame, bg=CARD)
        fav_frame.pack(fill="x", pady=(12, 6), padx=10)
        tk.Label(fav_frame, text="All Exercises", bg=CARD,
                 font=("Segoe UI", 10, "bold")).pack(side="left")
        tk.Button(fav_frame, text="+ Add", bg=ACCENT, fg=BTN_FG,
                  command=self.add_custom_exercise).pack(side="right")

        # list area
        list_frame = tk.Frame(self.side_frame, bg=CARD)
        list_frame.pack(fill="both", expand=True, padx=8, pady=6)
        self.exercise_listbox = tk.Listbox(list_frame)
        self.exercise_listbox.pack(side="left", fill="both", expand=True)
        self.exercise_listbox.bind("<<ListboxSelect>>", self.on_exercise_select)

        # scrollbar
        sb = tk.Scrollbar(list_frame, orient="vertical",
                          command=self.exercise_listbox.yview)
        sb.pack(side="right", fill="y")
        self.exercise_listbox.config(yscrollcommand=sb.set)

        # content initial (placeholder)
        self.content_placeholder()

    def content_placeholder(self):
        for w in self.content_frame.winfo_children():
            w.destroy()
        card = tk.Frame(self.content_frame, bg=CARD)
        card.place(relx=0.5, rely=0.5, anchor="center", width=700, height=520)
        tk.Label(card, text="Select an exercise from the left",
                 bg=CARD, fg="#777777", font=("Segoe UI", 14)).pack(pady=20)

    def refresh_exercise_list(self):
        # fill listbox based on search & data
        self.exercise_listbox.delete(0, tk.END)
        search = self.search_var.get().strip().lower()
        all_ex = get_all_weight_exercises(self.data)
        all_ex_sorted = sorted(all_ex, key=lambda s: s.lower())
        for ex in all_ex_sorted:
            if search and search not in ex.lower():
                continue
            self.exercise_listbox.insert(tk.END, ex)
        # update recent and favorites
        self.update_recent_list()
        self.update_fav_list()

    def update_recent_list(self):
        # tampilkan exercise terakhir sekali saja per sesi
        hist = self.data.get("exercise_history", {})
        recent_entries = []
        for name, rec in hist.items():
            if rec.get("history"):
                # ambil tanggal terakhir dari history exercise ini
                last_date = rec["history"][-1].get("date")
                if last_date:
                    recent_entries.append((last_date, name))
        # urutkan berdasarkan tanggal terbaru
        recent_entries.sort(key=lambda x: x[0], reverse=True)
        top = [name for _, name in recent_entries[:3]]
        self.recent_listbox.delete(0, tk.END)
        for item in top:
            self.recent_listbox.insert(tk.END, item)

    def update_fav_list(self):
        hist = self.data.get("exercise_history", {})
        favs = [name for name, rec in hist.items() if rec.get("favorite")]
        self.fav_listbox.delete(0, tk.END)
        for item in sorted(favs, key=lambda s: s.lower()):
            self.fav_listbox.insert(tk.END, item)

    def on_recent_select(self, evt):
        sel = evt.widget.curselection()
        if not sel:
            return
        idx = sel[0]
        name = evt.widget.get(idx)
        try:
            pos = self.exercise_listbox.get(0, tk.END).index(name)
            self.exercise_listbox.select_clear(0, tk.END)
            self.exercise_listbox.select_set(pos)
            self.on_exercise_select()
        except ValueError:
            pass

    def on_fav_select(self, evt):
        sel = evt.widget.curselection()
        if not sel:
            return
        idx = sel[0]
        name = evt.widget.get(idx)
        try:
            pos = self.exercise_listbox.get(0, tk.END).index(name)
            self.exercise_listbox.select_clear(0, tk.END)
            self.exercise_listbox.select_set(pos)
            self.on_exercise_select()
        except ValueError:
            pass

    def add_custom_exercise(self):
        name = simpledialog.askstring("Add Exercise", "Exercise name:", parent=self)
        if not name:
            return
        custom = self.data.setdefault("custom_exercises", [])
        if name in custom:
            messagebox.showinfo("Info", "Custom exercise already exists.")
            return
        custom.append(name)
        Storage.save(self.data)
        self.refresh_exercise_list()
        messagebox.showinfo("Added", f"Custom exercise '{name}' added.")

    def on_exercise_select(self, evt=None):
        sel = self.exercise_listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        name = self.exercise_listbox.get(idx)
        self.open_exercise_detail(name)

    def open_exercise_detail(self, name):
        for w in self.content_frame.winfo_children():
            w.destroy()
        detail = ExerciseDetail(self.content_frame, name, self.data,
                                on_finish=self.on_exercise_finished,
                                on_fav_toggle=self.on_fav_toggle)
        detail.pack(expand=True, fill="both")

    def on_exercise_finished(self, data):
        self.data = data
        Storage.save(self.data)
        self.refresh_exercise_list()
        self.update_recent_list()
        self.update_fav_list()
        messagebox.showinfo("Saved", "Session saved.")

    def on_fav_toggle(self, name, is_fav):
        hist = self.data.setdefault("exercise_history", {})
        rec = ensure_history_for(self.data, name)
        rec["favorite"] = bool(is_fav)
        Storage.save(self.data)
        self.refresh_exercise_list()
        self.update_fav_list()

# -------------------------
# Exercise Detail (Weight)
# -------------------------
class ExerciseDetail(tk.Frame):
    def __init__(self, parent, name, data, on_finish, on_fav_toggle):
        super().__init__(parent, bg=BG)
        self.parent_data = data
        self.name = name
        self.on_finish = on_finish
        self.on_fav_toggle = on_fav_toggle

        self.history_rec = ensure_history_for(self.parent_data, self.name)
        self.set_rows = []  # each row: dict with widgets
        self._build_ui()

    def _build_ui(self):
        # layout two-column: left big title + controls at top-right
        top_frame = tk.Frame(self, bg=BG)
        top_frame.pack(fill="x", padx=12, pady=8)

        left = tk.Frame(top_frame, bg=BG)
        left.pack(side="left", anchor="w")

        title = tk.Label(left, text=self.name.upper(), bg=BG, fg=TEXT, font=("Segoe UI", 26, "bold"))
        title.pack(anchor="w")

        sub = tk.Label(left, text="Weight Training", bg=BG, fg="#666666", font=("Segoe UI", 12))
        sub.pack(anchor="w", pady=(4,0))

        right = tk.Frame(top_frame, bg=BG)
        right.pack(side="right", anchor="e")

        # favorite toggle
        fav_text = "★" if self.history_rec.get("favorite") else "☆"
        self.fav_btn = tk.Button(right, text=fav_text, bg=BG, fg=ACCENT_DARK, font=("Segoe UI", 16), bd=0, command=self.toggle_fav)
        self.fav_btn.pack(side="right", padx=6)

        finish_btn = tk.Button(right, text="FINISH", bg=ACCENT_DARK, fg=BTN_FG, font=("Segoe UI", 12, "bold"), command=self.finish_pressed)
        finish_btn.pack(side="right", padx=6)

        # previous info
        prev_txt = "-"
        if self.history_rec.get("last_weight") is not None:
            prev_txt = f"{self.history_rec['last_weight']} Kg × {self.history_rec['last_reps']}"
        prev_label = tk.Label(self, text=f"Previous: {prev_txt}", bg=BG, fg="#444444", font=("Segoe UI", 12))
        prev_label.pack(anchor="w", padx=18)

        # sets area (inside card)
        card = tk.Frame(self, bg=CARD)
        card.place(relx=0.5, rely=0.58, anchor="center", width=700, height=420)

        # header row
        hdr = tk.Frame(card, bg=CARD)
        hdr.pack(fill="x", pady=8, padx=8)
        tk.Label(hdr, text="SET", bg=CARD, font=("Segoe UI", 10, "bold"), width=6).grid(row=0, column=0)
        tk.Label(hdr, text="KG (Kg)", bg=CARD, font=("Segoe UI", 10, "bold"), width=12).grid(row=0, column=1)
        tk.Label(hdr, text="REPS", bg=CARD, font=("Segoe UI", 10, "bold"), width=12).grid(row=0, column=2)
        tk.Label(hdr, text="", bg=CARD, width=6).grid(row=0, column=3)

        self.set_list_area = tk.Frame(card, bg=CARD)
        self.set_list_area.pack(fill="both", expand=True, padx=6, pady=(0,6))

        # add set button area (ke bawah)
        self.add_holder = tk.Frame(card, bg=CARD)
        self.add_holder.pack(fill="x", pady=6)
        self.add_btn = tk.Button(self.add_holder, text="+ Add Set", bg=ACCENT, fg=BTN_FG, command=self.add_set)
        self.add_btn.pack(pady=8)

        # prefill nothing (start empty as requested)
        # but also allow quick add one set
        # show hint
        hint = tk.Label(self, text="Press + Add Set to add a set. Delete with X.", bg=BG, fg="#666666", font=("Segoe UI", 10))
        hint.pack(anchor="w", padx=18, pady=(6,0))

    def toggle_fav(self):
        cur = bool(self.history_rec.get("favorite"))
        self.history_rec["favorite"] = not cur
        self.fav_btn.config(text="★" if not cur else "☆")
        # callback to update saved data
        self.on_fav_toggle(self.name, not cur)

    def add_set(self):
        idx = len(self.set_rows) + 1
        row = tk.Frame(self.set_list_area, bg=CARD)
        row.pack(fill="x", pady=6, padx=6)

        lbl = tk.Label(row, text=f"{idx}", bg=CARD, width=6, font=("Segoe UI", 11, "bold"))
        lbl.grid(row=0, column=0)

        ent_w = tk.Entry(row, width=12)
        ent_w.grid(row=0, column=1, padx=6, pady=4)

        ent_r = tk.Entry(row, width=12)
        ent_r.grid(row=0, column=2, padx=6, pady=4)

        del_btn = tk.Button(row, text="X", bg="#ff6b6b", fg="white", command=lambda r=row: self.remove_set_row(r), width=3)
        del_btn.grid(row=0, column=3, padx=6)

        self.set_rows.append({"frame": row, "weight": ent_w, "reps": ent_r, "del": del_btn})
        # re-position add button (it stays in add_holder, so no action needed because new rows above)
        self.reindex_sets()

    def remove_set_row(self, row_frame):
        # remove row from set_rows and destroy frame
        for i, r in enumerate(self.set_rows):
            if r["frame"] == row_frame:
                r["frame"].destroy()
                del self.set_rows[i]
                break
        self.reindex_sets()

    def reindex_sets(self):
        # update set numbers
        for idx, r in enumerate(self.set_rows, start=1):
            lbl = r["frame"].grid_slaves(row=0, column=0)
            # find label and update text
            # easier to just configure the first child
            for widget in r["frame"].grid_slaves(row=0, column=0):
                widget.config(text=str(idx))

    def collect_sets(self):
        collected = []
        for r in self.set_rows:
            w = r["weight"].get().strip()
            rep = r["reps"].get().strip()
            if not w or not rep:
                # skip incomplete set (require full sets for finish)
                return None, "All sets must have weight and reps filled."
            try:
                wv = float(w)
                rv = int(float(rep))
            except:
                return None, "Weight must be number and reps integer."
            collected.append({"weight": wv, "reps": rv})
        if not collected:
            return None, "No sets to save. Add at least one set."
        return collected, None

    def finish_pressed(self):
        sets, err = self.collect_sets()
        if err:
            messagebox.showerror("Invalid", err)
            return
        # update history
        rec = self.history_rec
        # update usage count
        rec["usage_count"] = rec.get("usage_count", 0) + 1
        # update last set as last of collected
        last = sets[-1]
        rec["last_weight"] = float(last["weight"])
        rec["last_reps"] = int(last["reps"])
        # append to session history; store timestamp
        for s in sets:
            rec.setdefault("history", []).append({"weight": s["weight"], "reps": s["reps"], "date": datetime.now().isoformat()})
        # save to parent data and callback
        self.parent_data = self.parent_data = self.parent_data if hasattr(self, 'parent_data') else None
        # the data store is stored in self.master.master.data (exercise dashboard holds it)
        # find top-level storage reference
        top = self.master.master.master  # WeightDashboard -> Frame -> QuickFitApp
        top.data = top.data  # ensures access
        # update underlying storage data structure
        top.data.setdefault("exercise_history", {})
        top.data["exercise_history"][self.name] = rec
        Storage.save(top.data)
        # call on_finish callback
        self.on_finish(top.data)

# -------------------------
# Run
# -------------------------
if __name__ == "__main__":
    root = QuickFitApp()
    root.mainloop()
