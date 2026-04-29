import random
import json
import os
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

# ---------------------------- Constants ----------------------------
HISTORY_FILE = "history.json"
TASKS_FILE = "tasks.json"

# Predefined tasks: (description, type)
PREDEFINED_TASKS = [
    ("Прочитать статью по Python", "study"),
    ("Сделать зарядку 15 минут", "sport"),
    ("Написать еженедельный отчёт", "work"),
    ("Изучить новый модуль библиотеки", "study"),
    ("Пробежка на свежем воздухе", "sport"),
    ("Провести встречу с командой", "work"),
    ("Решить задачу на алгоритмы", "study"),
    ("Планка 3 подхода", "sport"),
    ("Составить список дел на завтра", "work"),
]

# Type display mapping (for UI)
TYPE_DISPLAY = {
    "study": "📚 Учёба",
    "sport": "🏃 Спорт",
    "work": "💼 Работа"
}
REVERSE_TYPE_MAP = {v: k for k, v in TYPE_DISPLAY.items()}


# ---------------------------- Application Class ----------------------------
class RandomTaskApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Random Task Generator")
        self.root.geometry("700x500")
        self.root.resizable(True, True)

        # Data containers
        self.tasks = []          # list of {"description": str, "type": str}
        self.history = []        # list of {"description": str, "type": str, "timestamp": str}

        # Load saved data
        self.load_tasks()
        self.load_history()

        # Build GUI
        self.create_widgets()

        # Refresh display
        self.update_history_display()

        # Save on close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    # ---------------------------- Data Persistence ----------------------------
    def load_tasks(self):
        """Load tasks from JSON file or create predefined list."""
        if os.path.exists(TASKS_FILE):
            try:
                with open(TASKS_FILE, "r", encoding="utf-8") as f:
                    self.tasks = json.load(f)
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить задачи:\n{e}")
                self.tasks = [{"description": d, "type": t} for d, t in PREDEFINED_TASKS]
        else:
            self.tasks = [{"description": d, "type": t} for d, t in PREDEFINED_TASKS]

    def save_tasks(self):
        """Save current tasks list to JSON."""
        try:
            with open(TASKS_FILE, "w", encoding="utf-8") as f:
                json.dump(self.tasks, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить задачи:\n{e}")

    def load_history(self):
        """Load history from JSON file."""
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                    self.history = json.load(f)
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить историю:\n{e}")
                self.history = []
        else:
            self.history = []

    def save_history(self):
        """Save history to JSON file."""
        try:
            with open(HISTORY_FILE, "w", encoding="utf-8") as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить историю:\n{e}")

    # ---------------------------- GUI Creation ----------------------------
    def create_widgets(self):
        # Main container frames
        left_frame = ttk.Frame(self.root, padding=10)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        right_frame = ttk.Frame(self.root, padding=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # ----- Left side: Generation and Task Management -----
        # Generate button
        gen_btn = ttk.Button(left_frame, text="🎲 Сгенерировать задачу",
                             command=self.generate_task)
        gen_btn.pack(pady=10, fill=tk.X)

        # Separator
        ttk.Separator(left_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)

        # Add new task section
        add_label = ttk.Label(left_frame, text="Добавить новую задачу:", font=('Arial', 10, 'bold'))
        add_label.pack(anchor=tk.W, pady=(0, 5))

        task_desc_frame = ttk.Frame(left_frame)
        task_desc_frame.pack(fill=tk.X, pady=5)
        ttk.Label(task_desc_frame, text="Описание:").pack(side=tk.LEFT)
        self.new_task_entry = ttk.Entry(task_desc_frame)
        self.new_task_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))

        type_frame = ttk.Frame(left_frame)
        type_frame.pack(fill=tk.X, pady=5)
        ttk.Label(type_frame, text="Тип:").pack(side=tk.LEFT)
        self.type_combo = ttk.Combobox(type_frame, values=list(TYPE_DISPLAY.values()),
                                       state="readonly")
        self.type_combo.pack(side=tk.LEFT, padx=(5, 0))
        self.type_combo.current(0)   # default to first type

        add_btn = ttk.Button(left_frame, text="➕ Добавить задачу",
                             command=self.add_task)
        add_btn.pack(pady=10, fill=tk.X)

        # Info label (optional, shows task count)
        self.tasks_count_label = ttk.Label(left_frame, text="")
        self.tasks_count_label.pack(pady=5)
        self.update_tasks_count()

        # ----- Right side: History and Filter -----
        filter_frame = ttk.Frame(right_frame)
        filter_frame.pack(fill=tk.X, pady=(0, 5))
        ttk.Label(filter_frame, text="Фильтр по типу:").pack(side=tk.LEFT)
        self.filter_var = tk.StringVar(value="Все")
        filter_combo = ttk.Combobox(filter_frame, textvariable=self.filter_var,
                                    values=["Все"] + list(TYPE_DISPLAY.values()),
                                    state="readonly")
        filter_combo.pack(side=tk.LEFT, padx=(5, 0))
        filter_combo.bind("<<ComboboxSelected>>", lambda e: self.update_history_display())

        # History listbox with scrollbar
        list_frame = ttk.Frame(right_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.history_listbox = tk.Listbox(list_frame, yscrollcommand=scrollbar.set,
                                          font=('Consolas', 9), selectmode=tk.SINGLE)
        self.history_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.history_listbox.yview)

        # Optional clear history button (not required but handy)
        clear_btn = ttk.Button(right_frame, text="🗑 Очистить историю",
                               command=self.clear_history)
        clear_btn.pack(pady=5, fill=tk.X)

    def update_tasks_count(self):
        """Update the label showing number of available tasks."""
        self.tasks_count_label.config(text=f"Доступно задач: {len(self.tasks)}")

    # ---------------------------- Core Functionality ----------------------------
    def generate_task(self):
        """Select a random task and add it to history."""
        if not self.tasks:
            messagebox.showwarning("Нет задач", "Сначала добавьте хотя бы одну задачу!")
            return

        chosen = random.choice(self.tasks)
        history_entry = {
            "description": chosen["description"],
            "type": chosen["type"],
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.history.append(history_entry)
        self.save_history()
        self.update_history_display()
        # Optional: show a message
        messagebox.showinfo("Сгенерировано", f"Задача:\n{chosen['description']}\n"
                                             f"Тип: {TYPE_DISPLAY[chosen['type']]}")

    def add_task(self):
        """Add a new user-defined task (non‑empty description)."""
        description = self.new_task_entry.get().strip()
        if not description:
            messagebox.showerror("Ошибка", "Описание задачи не может быть пустым!")
            return

        # Get selected type (display string -> internal key)
        displayed_type = self.type_combo.get()
        if displayed_type not in REVERSE_TYPE_MAP:
            messagebox.showerror("Ошибка", "Выберите корректный тип задачи!")
            return
        task_type = REVERSE_TYPE_MAP[displayed_type]

        # Prevent duplicate? Not required, but can be allowed
        # Add to tasks list
        new_task = {"description": description, "type": task_type}
        self.tasks.append(new_task)
        self.save_tasks()
        self.update_tasks_count()

        # Clear entry field
        self.new_task_entry.delete(0, tk.END)
        messagebox.showinfo("Успех", f"Задача «{description}» добавлена!")

    def update_history_display(self):
        """Update the listbox with filtered history."""
        self.history_listbox.delete(0, tk.END)

        selected_filter = self.filter_var.get()
        filter_type = None if selected_filter == "Все" else REVERSE_TYPE_MAP.get(selected_filter)

        # Reverse to show newest at the bottom (optional: could be newest first)
        for entry in self.history:
            if filter_type is not None and entry["type"] != filter_type:
                continue
            display_text = f"{entry['description']}  [{TYPE_DISPLAY[entry['type']]}]"
            if "timestamp" in entry:
                display_text += f"   ({entry['timestamp']})"
            self.history_listbox.insert(tk.END, display_text)

    def clear_history(self):
        """Clear all history (asks for confirmation)."""
        if not self.history:
            return
        if messagebox.askyesno("Очистить историю", "Удалить всю историю задач?"):
            self.history.clear()
            self.save_history()
            self.update_history_display()

    def on_closing(self):
        """Save data and close application."""
        self.save_tasks()
        self.save_history()
        self.root.destroy()


# ---------------------------- Main ----------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = RandomTaskApp(root)
    root.mainloop()