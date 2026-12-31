import json
import os
import time
from pathlib import Path
from tkinter import messagebox

import customtkinter as ctk

from pypresence import Presence, ActivityType

CONFIG = Path(os.getenv("APPDATA") or Path.home()) / "DiscordRPC" / "config.json"

FIELDS = [
    ("client_id", "Application ID *"),
    ("name", "Nom affiché (optionnel)"),
    ("details", "Ligne 1 (détails)"),
    ("state", "Ligne 2 (état)"),
    ("large_image", "Grande image (clé ou URL)"),
    ("large_text", "Texte grande image"),
    ("small_image", "Petite image (clé ou URL)"),
    ("small_text", "Texte petite image"),
    ("button1_label", "Bouton 1 : texte"),
    ("button1_url", "Bouton 1 : lien https://"),
    ("button2_label", "Bouton 2 : texte"),
    ("button2_url", "Bouton 2 : lien https://"),
]

TYPES = {
    "Joue à": ActivityType.PLAYING,
    "Écoute": ActivityType.LISTENING,
    "Regarde": ActivityType.WATCHING,
    "Participe à": ActivityType.COMPETING,
}


BG, PANEL, FIELD = "#17132B", "#221D3D", "#2E2852"
TEXT, MUTED, ACCENT, HOVER = "#F4F1FF", "#A49DC9", "#7C6CFF", "#6655E8"
MINT, ROSE = "#5EE6B5", "#FF7A9E"

TABS = {
    "Texte": ["client_id", "name", "details", "state"],
    "Images": ["large_image", "large_text", "small_image", "small_text"],
    "Boutons": ["button1_label", "button1_url", "button2_label", "button2_url"],
}


def font(size, weight="normal"):
    return ctk.CTkFont("Segoe UI", size, weight)


class DiscordRPC(ctk.CTk):
    def __init__(self):
        super().__init__(fg_color=BG)
        self.title("DiscordRPC")
        self.resizable(False, False)
        self.rpc = self.rpc_id = self.started_at = None

        saved = self.load()
        self.vars = {k: ctk.StringVar(value=saved.get(k, "")) for k, _ in FIELDS}
        self.type_var = ctk.StringVar(value=saved.get("type", "Joue à"))
        self.timer = ctk.BooleanVar(value=saved.get("timer", True))

        ctk.CTkLabel(self, text="DiscordRPC", font=font(28, "bold"), text_color=TEXT).grid(
            row=0, column=0, sticky="w", padx=24, pady=(18, 4))
        self.status = ctk.CTkLabel(self, font=font(13), text="● Déconnecté", text_color=MUTED)
        self.status.grid(row=0, column=1, sticky="e", padx=24, pady=(18, 4))

        self.build_form()
        self.build_preview()

        for var in (*self.vars.values(), self.type_var, self.timer):
            var.trace_add("write", lambda *_: self.refresh())
        self.refresh()
        self.tick()
        self.protocol("WM_DELETE_WINDOW", self.quit_app)

    def build_form(self):
        tabs = ctk.CTkTabview(
            self, width=380, height=330, corner_radius=16, fg_color=PANEL,
            segmented_button_fg_color=FIELD, segmented_button_unselected_color=FIELD,
            segmented_button_selected_color=ACCENT,
            segmented_button_selected_hover_color=HOVER, text_color=TEXT)
        tabs.grid(row=1, column=0, padx=(24, 12), pady=8, sticky="n")
        labels = dict(FIELDS)
        for title, keys in TABS.items():
            tab = tabs.add(title)
            for key in keys:
                ctk.CTkLabel(tab, text=labels[key], font=font(12), text_color=MUTED,
                             height=18).pack(anchor="w", padx=8, pady=(6, 0))
                ctk.CTkEntry(tab, textvariable=self.vars[key], width=340, height=34,
                             corner_radius=8, border_width=0, fg_color=FIELD,
                             text_color=TEXT).pack(padx=8)

        options = ctk.CTkFrame(self, fg_color="transparent")
        options.grid(row=2, column=0, padx=(24, 12), sticky="ew")
        ctk.CTkOptionMenu(options, variable=self.type_var, values=list(TYPES),
                          fg_color=FIELD, button_color=FIELD, button_hover_color=HOVER,
                          text_color=TEXT).pack(side="left")
        ctk.CTkSwitch(options, text="Temps écoulé", variable=self.timer,
                      progress_color=ACCENT, text_color=TEXT).pack(side="right")

    def build_preview(self):
        card = ctk.CTkFrame(self, width=300, height=330, corner_radius=16, fg_color=PANEL)
        card.grid(row=1, column=1, padx=(12, 24), pady=8, sticky="n")
        card.grid_propagate(False)
        card.grid_columnconfigure(1, weight=1)

        self.head = ctk.CTkLabel(card, font=font(13, "bold"), text_color=MUTED)
        self.head.grid(row=0, column=0, columnspan=2, sticky="w", padx=16, pady=(14, 10))
        self.art = ctk.CTkLabel(card, width=76, height=76, corner_radius=14,
                                fg_color=ACCENT, text_color=TEXT, font=font(30, "bold"))
        self.art.grid(row=1, column=0, padx=(16, 12), sticky="n")

        info = ctk.CTkFrame(card, fg_color="transparent")
        info.grid(row=1, column=1, sticky="w")
        self.lines = []
        for color, weight in ((TEXT, "bold"), (TEXT, "normal"), (TEXT, "normal"), (MINT, "normal")):
            line = ctk.CTkLabel(info, font=font(13, weight), text_color=color,
                                height=19, width=170, anchor="w")
            line.pack(anchor="w")
            self.lines.append(line)

        self.previews = []
        for row in (2, 3):
            button = ctk.CTkLabel(card, height=34, corner_radius=8, fg_color=FIELD,
                                  text_color=TEXT, font=font(13))
            button.grid(row=row, column=0, columnspan=2, sticky="ew", padx=16,
                        pady=(14 if row == 2 else 6, 0))
            self.previews.append(button)

        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.grid(row=2, column=1, padx=(12, 24), sticky="ew")
        ctk.CTkButton(actions, text="Lancer", command=self.start, width=190, height=38,
                      fg_color=ACCENT, hover_color=HOVER, font=font(14, "bold")).pack(side="left")
        ctk.CTkButton(actions, text="Arrêter", command=self.stop, width=100, height=38,
                      fg_color=FIELD, hover_color=ROSE, text_color=TEXT).pack(side="right")
        ctk.CTkLabel(self, text="Aperçu indicatif : les images réelles apparaissent dans Discord.",
                     font=font(11), text_color=MUTED).grid(row=3, column=0, columnspan=2, pady=(8, 12))

    def refresh(self):
        v = self.values()
        name = v["name"] or "Ton application"
        self.head.configure(text=f"{self.type_var.get()} {name}"[:34])
        self.art.configure(text=name[0].upper())
        for line, text in zip(self.lines[:3], (name, v["details"], v["state"])):
            line.configure(text=text if len(text) <= 22 else text[:21] + "…")
        for i, button in enumerate(self.previews, 1):
            label = v[f"button{i}_label"]
            if label and v[f"button{i}_url"]:
                button.configure(text=label[:32])
                button.grid()
            else:
                button.grid_remove()

    def tick(self):
        if self.timer.get():
            secs = int(time.time()) - self.started_at if self.started_at else 0
            self.lines[3].configure(text=f"{secs // 3600:02}:{secs // 60 % 60:02}:{secs % 60:02}")
        else:
            self.lines[3].configure(text="")
        self.after(500, self.tick)

    def load(self):
        try:
            return json.loads(CONFIG.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    def values(self):
        return {k: v.get().strip() for k, v in self.vars.items()}

    def save(self):
        data = self.values() | {"type": self.type_var.get(), "timer": self.timer.get()}
        CONFIG.parent.mkdir(parents=True, exist_ok=True)
        CONFIG.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    def start(self):
        v = self.values()
        if not v["client_id"].isdigit():
            messagebox.showerror("DiscordRPC", "L'Application ID doit être une suite de chiffres.")
            return

        buttons = [
            {"label": v[f"button{i}_label"], "url": v[f"button{i}_url"]}
            for i in (1, 2)
            if v[f"button{i}_label"] and v[f"button{i}_url"]
        ]
        optional = ("name", "details", "state", "large_image", "large_text",
                    "small_image", "small_text")
        payload = {k: v[k] for k in optional if v[k]}
        payload["activity_type"] = TYPES[self.type_var.get()]
        if buttons:
            payload["buttons"] = buttons
        if self.timer.get():
            self.started_at = self.started_at or int(time.time())
            payload["start"] = self.started_at

        try:
            if self.rpc is None or self.rpc_id != v["client_id"]:
                self.stop()
                rpc = Presence(v["client_id"])
                rpc.connect()
                self.rpc, self.rpc_id = rpc, v["client_id"]
            self.rpc.update(**payload)
            self.save()
            self.status.configure(text="● Activité en ligne", text_color=MINT)
        except Exception as e:
            self.stop()
            messagebox.showerror("DiscordRPC", f"Erreur : {e}\n\nDiscord est-il bien ouvert ?")

    def stop(self):
        if self.rpc:
            try:
                self.rpc.clear()
                self.rpc.close()
            except Exception:
                pass
        self.rpc = None
        self.started_at = None
        self.status.configure(text="● Déconnecté", text_color=MUTED)

    def quit_app(self):
        self.stop()
        self.destroy()


if __name__ == "__main__":
    DiscordRPC().mainloop()
