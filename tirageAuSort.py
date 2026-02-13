from __future__ import annotations

import tkinter as tk
from dataclasses import dataclass
from random import choices
from tkinter import messagebox

# Pondération punitive (modifiable)
CATEGORY_WEIGHTS = {1: 1, 2: 3, 3: 9, 4: 27}


@dataclass(slots=True)
class Participant:
    name: str
    category: int
    draws: int = 0

    @property
    def weight(self) -> float:
        return CATEGORY_WEIGHTS.get(self.category, 1)


class RaffleApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Tirage Corvées (simulation pondérée)")
        self.geometry("900x600")

        self.participants: list[Participant] = []
        self._build_ui()
        self.refresh()

    # ---------------- UI ----------------

    def _build_ui(self) -> None:
        self.columnconfigure(0, weight=2)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)

        top = tk.Frame(self)
        top.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="ew")

        tk.Label(top, text="Nom :").pack(side="left")
        self.name_var = tk.StringVar()
        tk.Entry(top, textvariable=self.name_var, width=16).pack(side="left", padx=5)

        tk.Label(top, text="Catégorie (1-4) :").pack(side="left")
        self.cat_var = tk.IntVar(value=1)
        tk.Spinbox(top, from_=1, to=4, textvariable=self.cat_var, width=3).pack(side="left", padx=5)

        tk.Button(top, text="Ajouter", command=self.add_participant).pack(side="left", padx=6)

        # ---- Liste participants
        left = tk.Frame(self)
        left.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
        left.rowconfigure(1, weight=1)
        left.columnconfigure(0, weight=1)

        tk.Label(left, text="Participants (catégorie + résultats simulation)").grid(row=0, column=0, sticky="w")

        self.part_list = tk.Listbox(left)
        self.part_list.grid(row=1, column=0, sticky="nsew")

        tk.Button(left, text="Supprimer", command=self.remove_selected).grid(row=2, column=0, pady=6, sticky="w")

        # ---- Paramètres simulation
        right = tk.Frame(self)
        right.grid(row=1, column=1, padx=10, pady=10, sticky="nsew")
        right.rowconfigure(6, weight=1)
        right.columnconfigure(0, weight=1)

        tk.Label(right, text="Nombre de simulations :").grid(row=0, column=0, sticky="w")
        self.sim_var = tk.IntVar(value=1000)
        tk.Entry(right, textvariable=self.sim_var, width=10).grid(row=1, column=0, sticky="w")

        tk.Label(right, text="Nombre de personnes à sélectionner :").grid(row=2, column=0, sticky="w")
        self.select_var = tk.IntVar(value=1)
        self.select_spin = tk.Spinbox(right, from_=1, to=1, textvariable=self.select_var, width=6)
        self.select_spin.grid(row=3, column=0, sticky="w")

        tk.Button(right, text="🚀 Lancer simulation (reset à 0)", command=self.simulate, height=2)\
            .grid(row=4, column=0, pady=10, sticky="ew")

        tk.Label(right, text="Sélection finale (les plus tirés)").grid(row=5, column=0, sticky="w")

        self.result_list = tk.Listbox(right)
        self.result_list.grid(row=6, column=0, sticky="nsew")

    # ---------------- Helpers ----------------

    def refresh(self) -> None:
        self.part_list.delete(0, tk.END)
        self.part_list.insert(
            tk.END,
            *[f"{p.name} | Cat {p.category} | Tiré {p.draws}x" for p in self.participants]
        )

        max_people = max(1, len(self.participants))
        self.select_spin.config(to=max_people)
        if self.select_var.get() > max_people:
            self.select_var.set(max_people)

    def _reset_draws(self) -> None:
        for p in self.participants:
            p.draws = 0

    # ---------------- Actions ----------------

    def add_participant(self) -> None:
        name = self.name_var.get().strip()
        if not name:
            return
        if any(p.name == name for p in self.participants):
            messagebox.showinfo("Info", "Déjà présent.")
            return
        self.participants.append(Participant(name, self.cat_var.get()))
        self.name_var.set("")
        self.refresh()

    def remove_selected(self) -> None:
        for i in reversed(self.part_list.curselection()):
            self.participants.pop(i)
        self.refresh()

    def simulate(self) -> None:
        if not self.participants:
            messagebox.showwarning("Erreur", "Aucun participant.")
            return

        try:
            simulations = int(self.sim_var.get())
            select_n = int(self.select_var.get())
        except Exception:
            messagebox.showwarning("Erreur", "Paramètres invalides.")
            return

        simulations = max(1, simulations)
        select_n = max(1, min(select_n, len(self.participants)))

        # ✅ IMPORTANT: chaque simulation repart de 0
        self._reset_draws()
        self.result_list.delete(0, tk.END)

        # Simulation : 1 tirage = on tire tout le monde une fois (sans remise) selon poids
        for _ in range(simulations):
            pool = self.participants[:]
            while pool:
                w = choices(pool, weights=[p.weight for p in pool], k=1)[0]
                w.draws += 1
                pool.remove(w)

        ranked = sorted(self.participants, key=lambda p: p.draws, reverse=True)

        for p in ranked[:select_n]:
            self.result_list.insert(tk.END, f"{p.name} | Cat {p.category} | Tiré {p.draws}x")

        self.refresh()


if __name__ == "__main__":
    RaffleApp().mainloop()
