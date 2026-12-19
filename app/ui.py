import threading
import tkinter as tk
from tkinter import ttk, messagebox
import webbrowser

from app.config import load_settings, save_settings
from app.twitch_api import TwitchClient, TwitchAPIError

class StreamMonitorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Twitch Stream Monitor")
        self.root.geometry("680x510")
        self.root.minsize(620, 460)
        self.root.configure(bg="#17171d")
        self.settings = load_settings()
        self.checking = False
        self._build()

    def _build(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#20202a")
        style.configure("TLabel", background="#20202a", foreground="#f2f2f5", font=("Segoe UI", 10))
        style.configure("Title.TLabel", font=("Segoe UI", 20, "bold"), foreground="#bf94ff")
        style.configure("TButton", font=("Segoe UI", 10), padding=8)
        style.configure("TEntry", padding=6)

        outer = ttk.Frame(self.root, padding=22)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="TWITCH STREAM MONITOR", style="Title.TLabel").pack(anchor="w")
        ttk.Label(outer, text="Suivi en lecture seule via l’API officielle Twitch").pack(anchor="w", pady=(2, 18))

        form = ttk.Frame(outer, padding=15)
        form.pack(fill="x")
        self.channel = self._field(form, "Chaîne Twitch", self.settings.get("channel", ""), 0)
        self.client_id = self._field(form, "Client ID Twitch", self.settings.get("client_id", ""), 1)
        self.client_secret = self._field(form, "Client Secret Twitch", "", 2, show="•")

        ttk.Label(form, text="Le secret n’est pas enregistré dans les paramètres.").grid(
            row=3, column=0, columnspan=2, sticky="w", pady=(5, 0)
        )
        buttons = ttk.Frame(outer)
        buttons.pack(fill="x", pady=14)
        ttk.Button(buttons, text="Vérifier le live", command=self.check_stream).pack(side="left")
        ttk.Button(buttons, text="Ouvrir la chaîne", command=self.open_channel).pack(side="left", padx=8)
        ttk.Button(buttons, text="Enregistrer la chaîne et le Client ID", command=self.save).pack(side="right")

        panel = ttk.Frame(outer, padding=18)
        panel.pack(fill="both", expand=True)
        ttk.Label(panel, text="ÉTAT DU STREAM", foreground="#bf94ff").pack(anchor="w")
        self.status = ttk.Label(panel, text="En attente d'une vérification", font=("Segoe UI", 15, "bold"))
        self.status.pack(anchor="w", pady=(10, 14))
        self.details = ttk.Label(panel, text="Les informations du live apparaîtront ici.", justify="left")
        self.details.pack(anchor="w")
        self.log = tk.Text(panel, height=5, bg="#111116", fg="#d8d8e0",
                           insertbackground="white", relief="flat", wrap="word")
        self.log.pack(fill="both", expand=True, pady=(18, 0))
        self._log("Application prête.")

    def _field(self, parent, label, value, row, show=None):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=6)
        entry = ttk.Entry(parent, width=48, show=show)
        entry.grid(row=row, column=1, sticky="ew", padx=(14, 0), pady=6)
        entry.insert(0, value)
        parent.columnconfigure(1, weight=1)
        return entry

    def _log(self, message):
        self.log.insert("end", message + "\n")
        self.log.see("end")

    def save(self):
        save_settings({
            "channel": self.channel.get().strip().lstrip("@"),
            "client_id": self.client_id.get().strip(),
        })
        self._log("Paramètres enregistrés localement (sans le Client Secret).")
        messagebox.showinfo("Enregistré", "Chaîne et Client ID enregistrés.")

    def open_channel(self):
        channel = self.channel.get().strip().lstrip("@")
        if not channel:
            messagebox.showwarning("Chaîne manquante", "Saisis le nom de la chaîne Twitch.")
            return
        webbrowser.open(f"https://www.twitch.tv/{channel}")

    def check_stream(self):
        if self.checking:
            return
        channel = self.channel.get().strip().lstrip("@")
        client_id = self.client_id.get().strip()
        secret = self.client_secret.get().strip()
        if not channel or not client_id or not secret:
            messagebox.showwarning(
                "Informations manquantes",
                "Renseigne la chaîne, le Client ID et le Client Secret Twitch."
            )
            return
        self.checking = True
        self.status.config(text="Vérification en cours…")
        self._log(f"Vérification de la chaîne {channel}…")
        threading.Thread(target=self._worker, args=(channel, client_id, secret), daemon=True).start()

    def _worker(self, channel, client_id, secret):
        try:
            stream = TwitchClient(client_id, secret).get_stream(channel)
            self.root.after(0, self._show_result, channel, stream, None)
        except TwitchAPIError as exc:
            self.root.after(0, self._show_result, channel, None, str(exc))

    def _show_result(self, channel, stream, error):
        self.checking = False
        if error:
            self.status.config(text="Erreur de vérification")
            self.details.config(text=error)
            self._log("ERREUR : " + error)
        elif stream is None:
            self.status.config(text="HORS LIGNE")
            self.details.config(text=f"La chaîne {channel} n'est pas en direct actuellement.")
            self._log(f"{channel} est hors ligne.")
        else:
            title = stream.get("title") or "(sans titre)"
            game = stream.get("game_name") or "Catégorie non renseignée"
            viewers = stream.get("viewer_count", "—")
            started = stream.get("started_at", "—")
            self.status.config(text="EN DIRECT")
            self.details.config(text=(
                f"Chaîne : {channel}\nTitre : {title}\nCatégorie : {game}\n"
                f"Spectateurs déclarés par Twitch : {viewers}\nDébut du live : {started}"
            ))
            self._log(f"{channel} est en direct — {viewers} spectateurs.")
