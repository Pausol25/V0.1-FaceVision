"""Desktop start menu for FaceVision."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable
from pathlib import Path
from tkinter import messagebox

from recognition.face_registry import FaceRegistry


class StartMenu:
    """Show a small launcher before the webcam is opened."""

    def __init__(self, open_camera: Callable[[], None], people_path: str | Path):
        self.open_camera = open_camera
        self.people_path = Path(people_path)
        self.window = tk.Tk()
        self.window.title("FaceVision")
        self.window.geometry("1920x1080")
        self.window.minsize(1024, 720)
        self.window.configure(background="#0b1220")
        self.window.protocol("WM_DELETE_WINDOW", self.window.destroy)
        self._build()

    def show(self) -> None:
        """Start the menu event loop."""
        self.window.mainloop()

    def _build(self) -> None:
        header = tk.Frame(self.window, background="#111c32", height=105, padx=90)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(
            header,
            text="FV",
            font=("Segoe UI", 23, "bold"),
            foreground="#ffffff",
            background="#2563eb",
            padx=18,
            pady=10,
        ).pack(side="left", pady=20)
        tk.Label(
            header,
            text="FaceVision",
            font=("Segoe UI", 24, "bold"),
            foreground="#f8fafc",
            background="#111c32",
        ).pack(side="left", padx=18)
        tk.Label(
            header,
            text="LOCAL AND PRIVATE FACE RECOGNITION",
            font=("Segoe UI", 11, "bold"),
            foreground="#94a3b8",
            background="#111c32",
        ).pack(side="right", pady=43)

        content = tk.Frame(self.window, background="#0b1220", padx=180, pady=125)
        content.pack(expand=True, fill="both")

        introduction = tk.Frame(content, background="#0b1220", width=720)
        introduction.pack(side="left", expand=True, fill="both", padx=(0, 100))
        introduction.pack_propagate(False)
        tk.Label(
            introduction,
            text="Face recognition\nmade simple.",
            font=("Segoe UI", 42, "bold"),
            justify="left",
            anchor="w",
            foreground="#f8fafc",
            background="#0b1220",
        ).pack(anchor="w", pady=(85, 25))
        tk.Label(
            introduction,
            text=(
                "Use your webcam to detect faces, register people locally, "
                "and recognise saved profiles."
            ),
            font=("Segoe UI", 16),
            justify="left",
            wraplength=650,
            anchor="w",
            foreground="#a8b6cc",
            background="#0b1220",
        ).pack(anchor="w")
        status = tk.Frame(introduction, background="#13233d", padx=22, pady=16)
        status.pack(anchor="w", pady=(55, 0))
        tk.Label(
            status,
            text="●  SYSTEM READY",
            font=("Segoe UI", 11, "bold"),
            foreground="#5eead4",
            background="#13233d",
        ).pack(anchor="w")
        tk.Label(
            status,
            text="Camera target: 1920 × 1080  •  Data stored locally",
            font=("Segoe UI", 11),
            foreground="#cbd5e1",
            background="#13233d",
        ).pack(anchor="w", pady=(6, 0))

        action_card = tk.Frame(content, background="#16243c", padx=55, pady=50)
        action_card.pack(side="right", fill="y")
        tk.Label(
            action_card,
            text="Get started",
            font=("Segoe UI", 25, "bold"),
            foreground="#f8fafc",
            background="#16243c",
        ).pack(anchor="w")
        tk.Label(
            action_card,
            text="Choose what you want to do.",
            font=("Segoe UI", 13),
            foreground="#a8b6cc",
            background="#16243c",
        ).pack(anchor="w", pady=(8, 42))

        tk.Button(
            action_card,
            text="Open camera   ›",
            command=self._open_camera,
            font=("Segoe UI", 16, "bold"),
            foreground="#ffffff",
            background="#2563eb",
            activebackground="#1d4ed8",
            activeforeground="#ffffff",
            borderwidth=0,
            cursor="hand2",
            padx=32,
            pady=18,
        ).pack(fill="x", ipady=4)
        tk.Button(
            action_card,
            text="Manage people",
            command=self._manage_people,
            font=("Segoe UI", 14, "bold"),
            foreground="#ffffff",
            background="#334155",
            activebackground="#475569",
            activeforeground="#ffffff",
            borderwidth=0,
            cursor="hand2",
            padx=32,
            pady=16,
        ).pack(fill="x", pady=(16, 0))
        tk.Button(
            action_card,
            text="Exit",
            command=self.window.destroy,
            font=("Segoe UI", 12),
            foreground="#b8c5d9",
            background="#16243c",
            activebackground="#1f2937",
            activeforeground="#ffffff",
            borderwidth=0,
            cursor="hand2",
            pady=12,
        ).pack(fill="x", pady=(25, 0))

        tk.Label(
            self.window,
            text="Developed by Pau Solàs",
            font=("Segoe UI", 10),
            foreground="#64748b",
            background="#0b1220",
        ).pack(side="bottom", pady=(0, 32))

    def _open_camera(self) -> None:
        self.window.withdraw()
        try:
            self.open_camera()
        finally:
            if self.window.winfo_exists():
                self.window.deiconify()

    def _manage_people(self) -> None:
        dialog = tk.Toplevel(self.window)
        dialog.title("Manage registered people")
        dialog.geometry("900x650")
        dialog.minsize(700, 500)
        dialog.configure(background="#101827")
        dialog.transient(self.window)

        content = tk.Frame(dialog, background="#101827", padx=60, pady=50)
        content.pack(expand=True, fill="both")
        tk.Label(
            content,
            text="Registered people",
            font=("Segoe UI", 28, "bold"),
            foreground="#f8fafc",
            background="#101827",
        ).pack(anchor="w", pady=(0, 12))

        people_list = tk.Listbox(
            content,
            font=("Segoe UI", 14),
            background="#1f2937",
            foreground="#f8fafc",
            selectbackground="#2563eb",
            borderwidth=0,
            height=12,
        )
        people_list.pack(expand=True, fill="both")
        records: list[tuple[str, str, int]] = []

        def refresh() -> None:
            nonlocal records
            records = FaceRegistry(self.people_path).list_people()
            people_list.delete(0, tk.END)
            for _, name, sample_count in records:
                suffix = "sample" if sample_count == 1 else "samples"
                people_list.insert(tk.END, f"{name} ({sample_count} {suffix})")

        def delete_selected() -> None:
            selected = people_list.curselection()
            if not selected:
                messagebox.showinfo(
                    "Select a person", "Select a person to delete.", parent=dialog
                )
                return

            person_id, name, _ = records[selected[0]]
            confirmed = messagebox.askyesno(
                "Delete person",
                f"Delete {name} and all their locally stored face samples?",
                icon="warning",
                parent=dialog,
            )
            if confirmed:
                FaceRegistry(self.people_path).delete_person(person_id)
                refresh()

        actions = tk.Frame(content, background="#101827")
        actions.pack(fill="x", pady=(14, 0))
        tk.Button(
            actions,
            text="Refresh",
            command=refresh,
            font=("Segoe UI", 10),
            foreground="#ffffff",
            background="#334155",
            activebackground="#475569",
            activeforeground="#ffffff",
            borderwidth=0,
            padx=14,
            pady=8,
        ).pack(side="left")
        tk.Button(
            actions,
            text="Delete selected",
            command=delete_selected,
            font=("Segoe UI", 10, "bold"),
            foreground="#ffffff",
            background="#b91c1c",
            activebackground="#991b1b",
            activeforeground="#ffffff",
            borderwidth=0,
            padx=14,
            pady=8,
        ).pack(side="right")
        refresh()
