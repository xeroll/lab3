"""Лабораторная работа № 3. Текстовый редактор для файлов UTF-8."""

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox
from tkinter.scrolledtext import ScrolledText


FILE_TYPES = [("Текстовые файлы", "*.txt"), ("Все файлы", "*")]


class TextEditor:
    def __init__(self, window):
        self.window = window
        self.path = None
        window.geometry("640x400")
        window.minsize(320, 200)

        self.text = ScrolledText(window, wrap="word", padx=8, pady=8)
        self.text.pack(fill="both", expand=True)
        self.text.focus_set()
        self.setup_zoom()
        self.make_menu()
        self.set_document(None, "")
        window.protocol("WM_DELETE_WINDOW", self.close)

    def make_menu(self):
        menu = tk.Menu(self.window)
        file_menu = tk.Menu(menu, tearoff=False)
        file_menu.add_command(label="Создать", command=self.new_file)
        file_menu.add_command(label="Открыть…", command=self.open_file)
        file_menu.add_command(label="Сохранить", command=self.save_file)
        file_menu.add_command(label="Сохранить как…", command=self.save_as)
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.close)
        menu.add_cascade(label="Файл", menu=file_menu)

        view_menu = tk.Menu(menu, tearoff=False)
        view_menu.add_command(label="640 × 400",
                              command=lambda: self.window.geometry("640x400"))
        view_menu.add_command(label="900 × 600",
                              command=lambda: self.window.geometry("900x600"))
        self.add_theme_menu(view_menu)
        menu.add_cascade(label="Вид", menu=view_menu)
        self.window.config(menu=menu)

    def add_theme_menu(self, view_menu):
        self.theme = tk.StringVar(value="Светлая")
        theme_menu = tk.Menu(view_menu, tearoff=False)

        for name in ("Светлая", "Тёмная"):
            theme_menu.add_radiobutton(
                label=name,
                variable=self.theme,
                value=name,
                command=self.apply_theme,
            )

        view_menu.add_separator()
        view_menu.add_cascade(label="Тема", menu=theme_menu)
        self.apply_theme()

    def apply_theme(self):
        if self.theme.get() == "Тёмная":
            background = "#202020"
            foreground = "#f2f2f2"
            selection = "#345782"
        else:
            background = "#ffffff"
            foreground = "#171717"
            selection = "#0067b8"

        self.text.configure(
            background=background,
            foreground=foreground,
            insertbackground=foreground,
            selectbackground=selection,
            selectforeground="#ffffff",
        )

    def setup_zoom(self):
        from tkinter import font

        self.editor_font = font.Font(font=self.text.cget("font"))
        self.editor_font.configure(size=12)
        self.text.configure(font=self.editor_font)
        self.add_zoom_indicator()

        for key in ("plus", "equal", "KP_Add"):
            self.text.bind(f"<Control-{key}>", lambda event: self.zoom(1))

        for key in ("minus", "KP_Subtract"):
            self.text.bind(f"<Control-{key}>", lambda event: self.zoom(-1))

        self.text.bind("<Control-MouseWheel>", self.zoom_with_wheel)

        if self.window.tk.call("tk", "windowingsystem") == "x11":
            self.text.bind("<Control-Button-4>", lambda event: self.zoom(1))
            self.text.bind("<Control-Button-5>", lambda event: self.zoom(-1))

    def zoom_with_wheel(self, event):
        if event.delta > 0:
            return self.zoom(1)
        if event.delta < 0:
            return self.zoom(-1)
        return "break"

    def add_zoom_indicator(self):
        self.zoom_percent = 100
        self.zoom_label = tk.Label(self.window, text="100%", anchor="e", padx=8)
        self.zoom_label.pack(side="bottom", fill="x", before=self.text.frame)

    def zoom(self, step):
        self.zoom_percent = max(50, min(400, self.zoom_percent + step * 10))
        size = round(12 * self.zoom_percent / 100)
        self.editor_font.configure(size=size)
        self.zoom_label.configure(text=f"{self.zoom_percent}%")
        return "break"

    def set_document(self, path, content):
        """Заменяет текст после создания или успешного чтения файла."""
        self.text.delete("1.0", "end")
        self.text.insert("1.0", content)
        self.mark_saved(path)

    def mark_saved(self, path):
        self.path = path
        self.text.edit_modified(False)
        name = path.name if path else "Без имени"
        self.window.title(f"{name} — Текстовый редактор")

    def can_leave(self):
        """Можно ли закрыть или заменить текущий документ?"""
        if not self.text.edit_modified():
            return True
        answer = messagebox.askyesnocancel(
            "Несохранённые изменения", "Сохранить изменения в документе?",
            parent=self.window,
        )
        if answer is None:
            return False
        if answer:
            return self.save_file()
        return True

    def new_file(self):
        if self.can_leave():
            self.set_document(None, "")

    def open_file(self):
        name = filedialog.askopenfilename(parent=self.window,
                                          filetypes=FILE_TYPES)
        if not name or not self.can_leave():
            return
        path = Path(name)
        try:
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            messagebox.showerror("Ошибка открытия", str(error),
                                 parent=self.window)
            return
        self.set_document(path, content)

    def save_file(self):
        if self.path is None:
            return self.save_as()
        return self.write_file(self.path)

    def save_as(self):
        name = filedialog.asksaveasfilename(
            parent=self.window, defaultextension=".txt", filetypes=FILE_TYPES,
        )
        if not name:
            return False
        return self.write_file(Path(name))

    def write_file(self, path):
        # Tk добавляет служебный перевод строки в конец поля.
        content = self.text.get("1.0", "end-1c")
        try:
            path.write_text(content, encoding="utf-8")
        except (OSError, UnicodeError) as error:
            messagebox.showerror("Ошибка сохранения", str(error),
                                 parent=self.window)
            return False
        self.mark_saved(path)
        return True

    def close(self):
        if self.can_leave():
            self.window.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    TextEditor(root)
    root.mainloop()
