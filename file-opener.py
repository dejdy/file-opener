import csv
import os
import sys
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox


def open_file(path: str):
    path = os.path.abspath(os.path.expanduser(path))

    if not os.path.exists(path):
        messagebox.showerror("File not found", f"File does not exist:\n{path}")
        return

    try:
        if sys.platform.startswith("win"):
            os.startfile(path)  # type: ignore[attr-defined]
        elif sys.platform.startswith("darwin"):
            subprocess.run(["open", path], check=False)
        else:
            subprocess.run(["xdg-open", path], check=False)
    except Exception as e:
        messagebox.showerror("Open failed", f"Could not open:\n{path}\n\n{e}")


class CsvFileOpenerApp(tk.Tk):
    def __init__(self, csv_path: str):
        super().__init__()

        self.title("CSV File Opener")
        self.geometry("800x500")
        self.minsize(600, 350)

        self.configure(bg="#f4f6f8")

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Header.TLabel", font=("Segoe UI", 18, "bold"), background="#f4f6f8")
        style.configure("Card.TFrame", background="white")
        style.configure("TableHeader.TLabel", font=("Segoe UI", 10, "bold"), background="white")
        style.configure("Row.TLabel", font=("Segoe UI", 10), background="white")
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"))

        self.csv_path = csv_path
        self.rows = self.load_csv(csv_path)

        self.render()

    def load_csv(self, csv_path: str):
        if not os.path.exists(csv_path):
            messagebox.showerror("CSV not found", f"CSV file does not exist:\n{csv_path}")
            sys.exit(1)

        rows = []

        with open(csv_path, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)

            if not reader.fieldnames or "name" not in reader.fieldnames or "path" not in reader.fieldnames:
                messagebox.showerror(
                    "Invalid CSV",
                    "CSV must contain exactly or at least these columns:\nname,path"
                )
                sys.exit(1)

            for row in reader:
                name = row.get("name", "").strip()
                path = row.get("path", "").strip()

                if name or path:
                    rows.append({"name": name, "path": path})

        return rows

    def render(self):
        header = ttk.Label(self, text="CSV File Opener", style="Header.TLabel")
        header.pack(anchor="w", padx=24, pady=(20, 8))

        subtitle = ttk.Label(
            self,
            text=f"Loaded: {os.path.abspath(self.csv_path)}",
            background="#f4f6f8"
        )
        subtitle.pack(anchor="w", padx=24, pady=(0, 16))

        card = ttk.Frame(self, style="Card.TFrame", padding=16)
        card.pack(fill="both", expand=True, padx=24, pady=(0, 24))

        canvas = tk.Canvas(card, bg="white", highlightthickness=0)
        scrollbar = ttk.Scrollbar(card, orient="vertical", command=canvas.yview)
        table = ttk.Frame(canvas, style="Card.TFrame")

        table.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=table, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        ttk.Label(table, text="Name", style="TableHeader.TLabel").grid(row=0, column=0, sticky="w", padx=8, pady=8)
        ttk.Label(table, text="Path", style="TableHeader.TLabel").grid(row=0, column=1, sticky="w", padx=8, pady=8)
        ttk.Label(table, text="Action", style="TableHeader.TLabel").grid(row=0, column=2, sticky="w", padx=8, pady=8)

        table.columnconfigure(0, weight=1)
        table.columnconfigure(1, weight=3)

        for i, item in enumerate(self.rows, start=1):
            ttk.Label(table, text=item["name"], style="Row.TLabel").grid(row=i, column=0, sticky="w", padx=8, pady=6)
            ttk.Label(table, text=item["path"], style="Row.TLabel").grid(row=i, column=1, sticky="w", padx=8, pady=6)

            btn = ttk.Button(
                table,
                text="Open",
                style="Accent.TButton",
                command=lambda p=item["path"]: open_file(p)
            )
            btn.grid(row=i, column=2, sticky="w", padx=8, pady=6)


def main():
    if len(sys.argv) != 2:
        print("Usage:")
        print("  python app.py path/to/files.csv")
        sys.exit(1)

    app = CsvFileOpenerApp(sys.argv[1])
    app.mainloop()


if __name__ == "__main__":
    main()
