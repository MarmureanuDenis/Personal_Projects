import tkinter as tk
from tkinter import ttk, font, messagebox, filedialog
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.colors import ListedColormap
import matplotlib.gridspec as gridspec
import csv
import json
from datetime import datetime
import matplotlib.patches as patches
from matplotlib.widgets import Button

class SimulatorEpidemiologic(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Simulator Epidemiologic Profesional v3.0")
        self.configure(bg="#f0f0f0")
        self.geometry("1400x900")

        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(size=10)

        self.simulare_in_pauza = False
        self.pas_curent = 0
        self.mod_editare = True
        self.stare_selectata = 1  
        self.dimensiune_penseta = 1

        self.istoric_date = {
            'SIR': {'S': [], 'I': [], 'R': [], 'D': []},
            'SEIR': {'S': [], 'E': [], 'I': [], 'R': [], 'D': []},
            'SIRS': {'S': [], 'I': [], 'R': [], 'D': []}
        }

        self.scenarii_predefinite = {
            "Focar urban": {
                "descriere": "Simulare pentru un focar într-o zonă urbană densă",
                "latime": 150,
                "inaltime": 150,
                "infectie_initiala": 0.01,
                "prob_transmitere": 0.4,
                "perioada_infectioasa": 14,
                "mortalitate": 0.02,
                "model": "SEIR"
            },
            "Răspândire rurală": {
                "descriere": "Model pentru zone rurale cu densitate mică",
                "latime": 100,
                "inaltime": 100,
                "infectie_initiala": 0.005,
                "prob_transmitere": 0.2,
                "perioada_infectioasa": 10,
                "mortalitate": 0.015,
                "model": "SIR"
            },
            "Gripă sezonieră": {
                "descriere": "Model pentru gripă cu imunitate temporară",
                "latime": 120,
                "inaltime": 120,
                "infectie_initiala": 0.008,
                "prob_transmitere": 0.35,
                "perioada_infectioasa": 7,
                "mortalitate": 0.001,
                "model": "SIRS"
            }
        }

        self.setup_ui()
        self.adauga_meniu()

    def setup_ui(self):

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.tab_simulare = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_simulare, text="Simulare")

        self.tab_analiza = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_analiza, text="Analiză Statistică")

        self.tab_scenarii = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_scenarii, text="Scenarii")

        self.setup_tab_simulare()
        self.setup_tab_analiza()
        self.setup_tab_scenarii()

    def setup_tab_simulare(self):

        frame_principal = ttk.Frame(self.tab_simulare)
        frame_principal.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        frame_stanga_container = ttk.Frame(frame_principal)
        frame_stanga_container.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 5))

        canvas_stanga = tk.Canvas(frame_stanga_container, width=320, highlightthickness=0)
        scrollbar_stanga = ttk.Scrollbar(frame_stanga_container, orient="vertical", command=canvas_stanga.yview)

        frame_stanga = ttk.Frame(canvas_stanga)

        canvas_stanga.configure(yscrollcommand=scrollbar_stanga.set)

        canvas_stanga.pack(side="left", fill="both", expand=True)
        scrollbar_stanga.pack(side="right", fill="y")

        canvas_window = canvas_stanga.create_window((0, 0), window=frame_stanga, anchor="nw")

        frame_mod = ttk.LabelFrame(frame_stanga, text="Mod de operare")
        frame_mod.pack(fill=tk.X, pady=5)

        self.var_mod = tk.StringVar(value="editare")
        ttk.Radiobutton(frame_mod, text="Editare manuală", variable=self.var_mod, 
                    value="editare", command=self.schimba_mod).pack(anchor=tk.W, padx=5, pady=2)
        ttk.Radiobutton(frame_mod, text="Simulare automată", variable=self.var_mod, 
                    value="simulare", command=self.schimba_mod).pack(anchor=tk.W, padx=5, pady=2)

        self.frame_editare = ttk.LabelFrame(frame_stanga, text="Instrumente de editare")
        self.frame_editare.pack(fill=tk.X, pady=5)

        ttk.Label(self.frame_editare, text="Stare de aplicat:").pack(anchor=tk.W, padx=5, pady=2)
        self.var_stare_editare = tk.StringVar(value="Infectat")
        self.combo_stare = ttk.Combobox(self.frame_editare, textvariable=self.var_stare_editare, 
                                        state="readonly", width=15)
        self.combo_stare['values'] = ["Susceptibil", "Expus", "Infectat", "Recuperat", "Decedat"]
        self.combo_stare.pack(padx=5, pady=2)
        self.combo_stare.bind("<<ComboboxSelected>>", self.actualizeaza_stare_selectata)

        ttk.Label(self.frame_editare, text="Dimensiune pensetă:").pack(anchor=tk.W, padx=5, pady=2)
        self.var_dimensiune = tk.IntVar(value=1)
        ttk.Scale(self.frame_editare, from_=1, to=10, variable=self.var_dimensiune, 
                orient=tk.HORIZONTAL, command=self.actualizeaza_dimensiune_penseta).pack(padx=5, pady=2, fill=tk.X)
        self.label_dimensiune = ttk.Label(self.frame_editare, text="1x1")
        self.label_dimensiune.pack(pady=2)

        ttk.Label(self.frame_editare, text="Șabloane rapide:").pack(anchor=tk.W, padx=5, pady=(10, 2))
        ttk.Button(self.frame_editare, text="Focar central", 
                command=self.aplica_focar_central).pack(padx=5, pady=2, fill=tk.X)
        ttk.Button(self.frame_editare, text="Focare multiple", 
                command=self.aplica_focare_multiple).pack(padx=5, pady=2, fill=tk.X)
        ttk.Button(self.frame_editare, text="Distribuție aleatorie", 
                command=self.aplica_distributie_aleatoare).pack(padx=5, pady=2, fill=tk.X)
        ttk.Button(self.frame_editare, text="Curăță grid", 
                command=self.curata_grid).pack(padx=5, pady=2, fill=tk.X)

        self.frame_parametri = ttk.LabelFrame(frame_stanga, text="Parametri epidemiologici")
        self.frame_parametri.pack(fill=tk.X, pady=5)

        ttk.Label(self.frame_parametri, text="Model:").pack(anchor=tk.W, padx=5, pady=2)
        self.model_var = tk.StringVar(value="SEIR")
        self.model_combo = ttk.Combobox(self.frame_parametri, textvariable=self.model_var, 
                                    state="readonly", width=15)
        self.model_combo['values'] = ("SIR", "SEIR", "SIRS")
        self.model_combo.pack(padx=5, pady=2, fill=tk.X)
        self.model_combo.bind("<<ComboboxSelected>>", self.schimbare_model)

        self.parametri = {
            "latime_grid": ("Lățime grid", "100", "Numărul de celule pe orizontală"),
            "inaltime_grid": ("Înălțime grid", "100", "Numărul de celule pe verticală"),
            "probabilitate_transmitere": ("Rata de transmitere (β)", "0.3", "Probabilitatea transmiterii per contact"),
            "perioada_infectioasa": ("Perioada infecțioasă (zile)", "10", "Durata în care o persoană este infecțioasă"),
            "rata_mortalitate": ("Rata fatalității (CFR)", "0.02", "Proporția cazurilor fatale"),
            "perioada_incubatie": ("Perioada de incubație", "5", "Zile până la simptome (SEIR)"),
            "perioada_imunitate": ("Durata imunității", "30", "Zile de imunitate (SIRS)"),
            "pasi_simulare": ("Durata simulării (zile)", "200", "Numărul total de zile simulate"),
        }

        self.entrada_parametri = {}
        for cheie, (eticheta, valoare, tooltip) in self.parametri.items():
            frame_param = ttk.Frame(self.frame_parametri)
            frame_param.pack(fill=tk.X, pady=2)

            label = ttk.Label(frame_param, text=eticheta + ":")
            label.pack(side=tk.LEFT, padx=5)

            entry = ttk.Entry(frame_param, width=10)
            entry.insert(0, valoare)
            entry.pack(side=tk.RIGHT, padx=5)
            self.entrada_parametri[cheie] = entry

            self.create_tooltip(label, tooltip)

        self.frame_stats = ttk.LabelFrame(frame_stanga, text="Statistici în timp real")
        self.frame_stats.pack(fill=tk.X, pady=5)

        self.stats_vars = {}
        culori = {'S': '#3498db', 'E': '#f39c12', 'I': '#e74c3c', 'R': '#2ecc71', 'D': '#7f8c8d'}
        nume_complet = {'S': 'Susceptibili', 'E': 'Expuși', 'I': 'Infectați', 'R': 'Recuperați', 'D': 'Decedați'}

        for stat in ['S', 'E', 'I', 'R', 'D']:
            self.stats_vars[stat] = tk.StringVar(value="0 (0.0%)")
            frame_stat = ttk.Frame(self.frame_stats)
            frame_stat.pack(fill=tk.X, pady=1)

            canvas = tk.Canvas(frame_stat, width=15, height=15, highlightthickness=0)
            canvas.create_rectangle(0, 0, 15, 15, fill=culori[stat], outline="")
            canvas.pack(side=tk.LEFT, padx=(5, 2))

            ttk.Label(frame_stat, text=f"{nume_complet[stat]}:").pack(side=tk.LEFT)
            ttk.Label(frame_stat, textvariable=self.stats_vars[stat]).pack(side=tk.RIGHT, padx=5)

        self.frame_indicatori = ttk.LabelFrame(frame_stanga, text="Indicatori epidemiologici")
        self.frame_indicatori.pack(fill=tk.X, pady=5)

        self.r0_var = tk.StringVar(value="R₀: N/A")
        self.rt_var = tk.StringVar(value="Rt: N/A")
        self.attack_rate_var = tk.StringVar(value="Rata de atac: N/A")
        self.cfr_var = tk.StringVar(value="CFR observat: N/A")

        ttk.Label(self.frame_indicatori, textvariable=self.r0_var).pack(anchor=tk.W, padx=5, pady=2)
        ttk.Label(self.frame_indicatori, textvariable=self.rt_var).pack(anchor=tk.W, padx=5, pady=2)
        ttk.Label(self.frame_indicatori, textvariable=self.attack_rate_var).pack(anchor=tk.W, padx=5, pady=2)
        ttk.Label(self.frame_indicatori, textvariable=self.cfr_var).pack(anchor=tk.W, padx=5, pady=2)

        frame_butoane = ttk.Frame(frame_stanga)
        frame_butoane.pack(fill=tk.X, pady=10)

        self.btn_start = ttk.Button(frame_butoane, text="Start Simulare", 
                                command=self.start_simulare, state=tk.NORMAL)
        self.btn_start.pack(fill=tk.X, pady=2)

        self.btn_pauza = ttk.Button(frame_butoane, text="Pauză", 
                                command=self.pauza_simulare, state=tk.DISABLED)
        self.btn_pauza.pack(fill=tk.X, pady=2)

        self.btn_reset = ttk.Button(frame_butoane, text="Reset", 
                                command=self.reset_simulare)
        self.btn_reset.pack(fill=tk.X, pady=2)

        self.btn_export = ttk.Button(frame_butoane, text="Export Date", 
                                    command=self.export_date)
        self.btn_export.pack(fill=tk.X, pady=2)

        def configure_scroll_region(event=None):
            canvas_stanga.configure(scrollregion=canvas_stanga.bbox("all"))
            canvas_width = canvas_stanga.winfo_width()
            if canvas_width > 1:
                canvas_stanga.itemconfig(canvas_window, width=canvas_width)

        def on_canvas_configure(event):
            canvas_width = event.width
            canvas_stanga.itemconfig(canvas_window, width=canvas_width)

        frame_stanga.bind("<Configure>", configure_scroll_region)
        canvas_stanga.bind("<Configure>", on_canvas_configure)

        def on_mousewheel(event):
            canvas_stanga.yview_scroll(int(-1*(event.delta/120)), "units")

        def bind_mousewheel(event):
            canvas_stanga.bind_all("<MouseWheel>", on_mousewheel)

        def unbind_mousewheel(event):
            canvas_stanga.unbind_all("<MouseWheel>")

        canvas_stanga.bind('<Enter>', bind_mousewheel)
        canvas_stanga.bind('<Leave>', unbind_mousewheel)
        frame_stanga_container.bind('<Enter>', bind_mousewheel)
        frame_stanga_container.bind('<Leave>', unbind_mousewheel)

        frame_dreapta = ttk.Frame(frame_principal)
        frame_dreapta.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.setup_grid_canvas(frame_dreapta)

    def setup_grid_canvas(self, parent):

        frame_grid = ttk.LabelFrame(parent, text="Grid epidemiologic")
        frame_grid.pack(fill=tk.BOTH, expand=True)

        self.latime_grid = 100
        self.inaltime_grid = 100
        self.dimensiune_celula = 6

        canvas_frame = ttk.Frame(frame_grid)
        canvas_frame.pack(fill=tk.BOTH, expand=True)

        v_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL)
        h_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL)

        self.grid_canvas = tk.Canvas(canvas_frame, 
                                    width=600, height=600,
                                    scrollregion=(0, 0, 
                                                 self.latime_grid * self.dimensiune_celula,
                                                 self.inaltime_grid * self.dimensiune_celula),
                                    yscrollcommand=v_scrollbar.set,
                                    xscrollcommand=h_scrollbar.set)

        v_scrollbar.config(command=self.grid_canvas.yview)
        h_scrollbar.config(command=self.grid_canvas.xview)

        self.grid_canvas.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")

        canvas_frame.grid_rowconfigure(0, weight=1)
        canvas_frame.grid_columnconfigure(0, weight=1)

        self.grid = np.zeros((self.inaltime_grid, self.latime_grid), dtype=int)
        self.timer = np.zeros((self.inaltime_grid, self.latime_grid), dtype=int)

        self.seteaza_culorile()

        self.celule_canvas = {}
        self.deseneaza_grid()

        self.grid_canvas.bind("<Button-1>", self.click_grid)
        self.grid_canvas.bind("<B1-Motion>", self.drag_grid)
        self.grid_canvas.bind("<Button-3>", self.click_dreapta_grid)  

    def seteaza_culorile(self):
        tipModel = self.model_var.get()
        if(tipModel == "SEIR"):
            self.culori = {
                0: '#3498db',  
                1: '#f39c12',  
                2: '#e74c3c',  
                3: '#2ecc71',  
                4: '#7f8c8d'   
            }
            self.stari = {"Susceptibil": 0, "Expus": 1, "Infectat": 2, "Recuperat": 3, "Decedat": 4}
        elif(tipModel == "SIRS"):
            self.culori = {
                0: '#3498db',  
                1: '#e74c3c',  
                2: '#2ecc71',  
                3: '#7f8c8d'   
            }
            self.stari = {"Susceptibil": 0, "Infectat": 1, "Recuperat": 2, "Decedat": 3}
        else:
            self.culori = {
                0: '#3498db',  
                1: '#e74c3c',  
                2: '#2ecc71',  
                3: '#7f8c8d'   
            }
            self.stari = {"Susceptibil": 0, "Infectat": 1, "Recuperat": 2, "Decedat": 3}

    def deseneaza_grid(self):

        self.grid_canvas.delete("all")
        self.celule_canvas = {}

        for i in range(self.inaltime_grid):
            for j in range(self.latime_grid):
                x1 = j * self.dimensiune_celula
                y1 = i * self.dimensiune_celula
                x2 = x1 + self.dimensiune_celula
                y2 = y1 + self.dimensiune_celula

                culoare = self.culori[self.grid[i, j] if self.grid[i, j] < 5 else 0]

                rect = self.grid_canvas.create_rectangle(x1, y1, x2, y2, 
                                                        fill=culoare, 
                                                        outline="gray",
                                                        width=0.5)
                self.celule_canvas[(i, j)] = rect

        self.grid_canvas.config(scrollregion=self.grid_canvas.bbox("all"))

    def test_grafice_debug(self):

        self.notebook.select(1)  

        if hasattr(self, 'canvas_analiza'):
            print("Canvas analiză există")
            messagebox.showinfo("Test", "Canvas există - verificați tab-ul Analiză")
        else:
            print("Canvas analiză NU există")
            messagebox.showerror("Eroare", "Canvas analiză nu a fost creat!")

    def click_grid(self, event):
        if self.mod_editare:
            self.modifica_celula(event)

    def drag_grid(self, event):
        if self.mod_editare:
            self.modifica_celula(event)

    def click_dreapta_grid(self, event):
        if self.mod_editare:

            self.stare_selectata = 0
            self.modifica_celula(event)

            self.actualizeaza_stare_selectata()

    def modifica_celula(self, event):

        canvas_x = self.grid_canvas.canvasx(event.x)
        canvas_y = self.grid_canvas.canvasy(event.y)

        col = int(canvas_x // self.dimensiune_celula)
        row = int(canvas_y // self.dimensiune_celula)

        dim = self.dimensiune_penseta
        for di in range(-dim//2, dim//2 + 1):
            for dj in range(-dim//2, dim//2 + 1):
                ni, nj = row + di, col + dj
                if 0 <= ni < self.inaltime_grid and 0 <= nj < self.latime_grid:
                    self.grid[ni, nj] = self.stare_selectata

                    if (ni, nj) in self.celule_canvas:
                        culoare = self.culori[self.stare_selectata]
                        self.grid_canvas.itemconfig(self.celule_canvas[(ni, nj)], fill=culoare)

        self.actualizeaza_statistici()

    def actualizeaza_stare_selectata(self, event=None):
        stari = self.stari
        self.stare_selectata = stari.get(self.var_stare_editare.get(), 2)

    def seteaza_starile(self):
        self.state
        {"Susceptibil": 0, "Expus": 1, "Infectat": 2, "Recuperat": 3, "Decedat": 4}

    def actualizeaza_dimensiune_penseta(self, val):
        self.dimensiune_penseta = int(float(val))
        self.label_dimensiune.config(text=f"{self.dimensiune_penseta}x{self.dimensiune_penseta}")

    def schimba_mod(self):
        if self.var_mod.get() == "editare":
            self.mod_editare = True
            self.frame_editare.pack(fill=tk.X, pady=5, before=self.frame_parametri)
            self.btn_start.config(state=tk.NORMAL)
            self.btn_pauza.config(state=tk.NORMAL)
        else:
            self.mod_editare = False
            self.frame_editare.pack_forget()
            self.btn_start.config(state=tk.NORMAL)
            self.btn_pauza.config(state=tk.NORMAL)

    def aplica_focar_central(self):

        self.grid.fill(0)

        center_x, center_y = self.inaltime_grid // 2, self.latime_grid // 2
        radius = 5

        for i in range(max(0, center_x - radius), min(self.inaltime_grid, center_x + radius + 1)):
            for j in range(max(0, center_y - radius), min(self.latime_grid, center_y + radius + 1)):
                if np.sqrt((i - center_x)**2 + (j - center_y)**2) <= radius:
                    self.grid[i, j] = 2  

        self.seteaza_culorile()
        self.deseneaza_grid()
        self.actualizeaza_statistici()

    def aplica_focare_multiple(self):

        self.grid.fill(0)

        num_focare = np.random.randint(3, 6)

        for _ in range(num_focare):
            x = np.random.randint(10, self.inaltime_grid - 10)
            y = np.random.randint(10, self.latime_grid - 10)
            radius = np.random.randint(3, 7)

            for i in range(max(0, x - radius), min(self.inaltime_grid, x + radius + 1)):
                for j in range(max(0, y - radius), min(self.latime_grid, y + radius + 1)):
                    if np.sqrt((i - x)**2 + (j - y)**2) <= radius:
                        self.grid[i, j] = 2  

        self.seteaza_culorile()
        self.deseneaza_grid()
        self.actualizeaza_statistici()

    def aplica_distributie_aleatoare(self):

        dialog = tk.Toplevel(self)
        dialog.title("Distribuție aleatoare")
        dialog.geometry("300x150")

        ttk.Label(dialog, text="Procent din populație infectată:").pack(pady=10)

        var_procent = tk.DoubleVar(value=1.0)
        scale = ttk.Scale(dialog, from_=0.1, to=10.0, variable=var_procent, 
                         orient=tk.HORIZONTAL, length=200)
        scale.pack(pady=10)

        label_procent = ttk.Label(dialog, text="1.0%")
        label_procent.pack()

        def update_label(val):
            label_procent.config(text=f"{float(val):.1f}%")

        scale.config(command=update_label)

        def aplica():
            self.grid.fill(0)
            procent = var_procent.get() / 100
            mask = np.random.random((self.inaltime_grid, self.latime_grid)) < procent
            self.grid[mask] = 2  
            self.seteaza_culorile()
            self.deseneaza_grid()
            self.actualizeaza_statistici()
            dialog.destroy()

        ttk.Button(dialog, text="Aplică", command=aplica).pack(pady=10)

    def curata_grid(self):
        self.grid.fill(0)
        self.timer.fill(0)
        self.seteaza_culorile()
        self.deseneaza_grid()
        self.actualizeaza_statistici()

    def actualizeaza_statistici(self):
        total = self.grid.size

        if self.model_var.get() == "SEIR":
            counts = {
                'S': np.sum(self.grid == 0),
                'E': np.sum(self.grid == 1),
                'I': np.sum(self.grid == 2),
                'R': np.sum(self.grid == 3),
                'D': np.sum(self.grid == 4)
            }
        else:  
            counts = {
                'S': np.sum(self.grid == 0),
                'E': 0,
                'I': np.sum(self.grid == 1),
                'R': np.sum(self.grid == 2),
                'D': np.sum(self.grid == 3)
            }

        for stat, count in counts.items():
            if count > 0 or stat in ['S', 'E', 'I', 'R', 'D']:
                self.stats_vars[stat].set(f"{count} ({count/total*100:.1f}%)")

    def start_simulare(self):

            if np.sum(self.grid == 2) == 0 and np.sum(self.grid == 1) == 0:
                messagebox.showwarning("Atenție", "Nu există persoane infectate în grid!")
                return

            self.actualizeaza_parametri_din_ui()

            self.calculeaza_r0()

            self.simulare_activa = True
            self.simulare_in_pauza = False
            self.pas_curent = 0

            model = self.model_var.get()
            for key in self.istoric_date[model]:
                self.istoric_date[model][key] = []

            self.btn_start.config(state=tk.DISABLED)
            self.btn_pauza.config(state=tk.NORMAL)

            self.simuleaza_pas()

    def actualizeaza_parametri_din_ui(self):

        self.param_simulare = {
            'latime_grid': float(self.entrada_parametri['latime_grid'].get()),
            'inaltime_grid': float(self.entrada_parametri['inaltime_grid'].get()),
            'probabilitate_transmitere': float(self.entrada_parametri['probabilitate_transmitere'].get()),
            'perioada_infectioasa': int(self.entrada_parametri['perioada_infectioasa'].get()),
            'rata_mortalitate': float(self.entrada_parametri['rata_mortalitate'].get()),
            'pasi_simulare': int(self.entrada_parametri['pasi_simulare'].get())
        }

        if self.model_var.get() == "SEIR":
            self.param_simulare['perioada_incubatie'] = int(self.entrada_parametri['perioada_incubatie'].get())
        elif self.model_var.get() == "SIRS":
            self.param_simulare['perioada_imunitate'] = int(self.entrada_parametri['perioada_imunitate'].get())

    def calculeaza_r0(self):
        beta = self.param_simulare['probabilitate_transmitere']
        perioada = self.param_simulare['perioada_infectioasa']

        r0 = beta * perioada * 8
        self.r0_var.set(f"R₀: {r0:.2f}")

    def simuleaza_pas(self):
        if not self.simulare_activa or self.simulare_in_pauza:
            return

        if self.model_var.get() == "SIR":
            self.actualizeaza_simulare_SIR()
        elif self.model_var.get() == "SEIR":
            self.actualizeaza_simulare_SEIR()
        elif self.model_var.get() == "SIRS":
            self.actualizeaza_simulare_SIRS()

        self.seteaza_culorile()
        self.deseneaza_grid()
        self.actualizeaza_statistici()
        self.actualizeaza_indicatori()

        self.pas_curent += 1

        if self.pas_curent >= self.param_simulare['pasi_simulare']:
            self.opreste_simulare()
            messagebox.showinfo("Simulare completă", 
                              f"Simularea s-a încheiat după {self.pas_curent} zile.")
            return

        if self.model_var.get() == "SEIR":
            if np.sum(self.grid == 1) == 0 and np.sum(self.grid == 2) == 0:
                self.opreste_simulare()
                messagebox.showinfo("Simulare completă", 
                                  "Epidemia s-a stins - nu mai sunt persoane infectate sau expuse.")
                return
        else:
            if np.sum(self.grid == 1) == 0:
                self.opreste_simulare()
                messagebox.showinfo("Simulare completă", 
                                  "Epidemia s-a stins - nu mai sunt persoane infectate.")
                return

        self.after(100, self.simuleaza_pas)  

    def actualizeaza_simulare_SIR(self):
        new_grid = self.grid.copy()
        new_timer = self.timer.copy()

        beta = self.param_simulare['probabilitate_transmitere']
        perioada_inf = self.param_simulare['perioada_infectioasa']
        mortalitate = self.param_simulare['rata_mortalitate']

        vecini_infectati = self.numara_vecini_infectati_SIR()

        susceptibili = (self.grid == 0)
        prob_infectare = 1 - np.power(1 - beta, vecini_infectati)
        random_vals = np.random.random(self.grid.shape)
        nou_infectati = susceptibili & (vecini_infectati > 0) & (random_vals < prob_infectare)

        new_grid[nou_infectati] = 1
        new_timer[nou_infectati] = 1

        infectati = (self.grid == 1)
        new_timer[infectati] += 1

        terminat_infectie = infectati & (new_timer >= perioada_inf)
        random_vals = np.random.random(self.grid.shape)

        decedati = terminat_infectie & (random_vals < mortalitate)
        recuperati = terminat_infectie & ~decedati

        new_grid[decedati] = 3
        new_grid[recuperati] = 2
        new_timer[terminat_infectie] = 0

        self.grid = new_grid
        self.timer = new_timer

        self.salveaza_date_istoric()

    def actualizeaza_simulare_SEIR(self):
        new_grid = self.grid.copy()
        new_timer = self.timer.copy()

        beta = self.param_simulare['probabilitate_transmitere']
        perioada_inf = self.param_simulare['perioada_infectioasa']
        perioada_inc = self.param_simulare['perioada_incubatie']
        mortalitate = self.param_simulare['rata_mortalitate']

        vecini_infectati = self.numara_vecini_infectati_SEIR()

        susceptibili = (self.grid == 0)
        prob_infectare = 1 - np.power(1 - beta, vecini_infectati)
        random_vals = np.random.random(self.grid.shape)
        nou_expusi = susceptibili & (vecini_infectati > 0) & (random_vals < prob_infectare)

        new_grid[nou_expusi] = 1
        new_timer[nou_expusi] = 1

        expusi = (self.grid == 1)
        new_timer[expusi] += 1

        devine_infectat = expusi & (new_timer >= perioada_inc)
        new_grid[devine_infectat] = 2
        new_timer[devine_infectat] = 1

        infectati = (self.grid == 2)
        new_timer[infectati] += 1

        terminat_infectie = infectati & (new_timer >= perioada_inf)
        random_vals = np.random.random(self.grid.shape)

        decedati = terminat_infectie & (random_vals < mortalitate)
        recuperati = terminat_infectie & ~decedati

        new_grid[decedati] = 4
        new_grid[recuperati] = 3
        new_timer[terminat_infectie] = 0

        self.grid = new_grid
        self.timer = new_timer

        self.salveaza_date_istoric()

    def actualizeaza_simulare_SIRS(self):
        new_grid = self.grid.copy()
        new_timer = self.timer.copy()

        beta = self.param_simulare['probabilitate_transmitere']
        perioada_inf = self.param_simulare['perioada_infectioasa']
        perioada_imun = self.param_simulare['perioada_imunitate']
        mortalitate = self.param_simulare['rata_mortalitate']

        vecini_infectati = self.numara_vecini_infectati_SIR()

        susceptibili = (self.grid == 0)
        prob_infectare = 1 - np.power(1 - beta, vecini_infectati)
        random_vals = np.random.random(self.grid.shape)
        nou_infectati = susceptibili & (vecini_infectati > 0) & (random_vals < prob_infectare)

        new_grid[nou_infectati] = 1
        new_timer[nou_infectati] = 1

        infectati = (self.grid == 1)
        new_timer[infectati] += 1

        terminat_infectie = infectati & (new_timer >= perioada_inf)
        random_vals = np.random.random(self.grid.shape)

        decedati = terminat_infectie & (random_vals < mortalitate)
        recuperati = terminat_infectie & ~decedati

        new_grid[decedati] = 3
        new_grid[recuperati] = 2
        new_timer[terminat_infectie] = 0

        recuperati = (self.grid == 2)
        new_timer[recuperati] += 1

        pierde_imunitate = recuperati & (new_timer >= perioada_imun)
        new_grid[pierde_imunitate] = 0
        new_timer[pierde_imunitate] = 0

        self.grid = new_grid
        self.timer = new_timer

        self.salveaza_date_istoric()

    def numara_vecini_infectati_SIR(self):
        mask = (self.grid == 1).astype(int)

        vecini = np.zeros_like(mask)
        for di in [-1, 0, 1]:
            for dj in [-1, 0, 1]:
                if di == 0 and dj == 0:
                    continue
                vecini += np.roll(np.roll(mask, di, axis=0), dj, axis=1)

        return vecini

    def numara_vecini_infectati_SEIR(self):

        mask = (self.grid == 2).astype(int)

        vecini = np.zeros_like(mask)
        for di in [-1, 0, 1]:
            for dj in [-1, 0, 1]:
                if di == 0 and dj == 0:
                    continue
                vecini += np.roll(np.roll(mask, di, axis=0), dj, axis=1)

        return vecini

    def salveaza_date_istoric(self):
        model = self.model_var.get()
        total = self.grid.size

        if model == "SEIR":
            self.istoric_date[model]['S'].append(np.sum(self.grid == 0))
            self.istoric_date[model]['E'].append(np.sum(self.grid == 1))
            self.istoric_date[model]['I'].append(np.sum(self.grid == 2))
            self.istoric_date[model]['R'].append(np.sum(self.grid == 3))
            self.istoric_date[model]['D'].append(np.sum(self.grid == 4))
        else:  
            self.istoric_date[model]['S'].append(np.sum(self.grid == 0))
            self.istoric_date[model]['I'].append(np.sum(self.grid == 1))
            self.istoric_date[model]['R'].append(np.sum(self.grid == 2))
            self.istoric_date[model]['D'].append(np.sum(self.grid == 3))

    def actualizeaza_indicatori(self):
        model = self.model_var.get()
        total = self.grid.size

        if len(self.istoric_date[model]['I']) > 1:
            infectati_curent = self.istoric_date[model]['I'][-1]
            infectati_anterior = self.istoric_date[model]['I'][-2] if len(self.istoric_date[model]['I']) > 1 else infectati_curent

            if infectati_anterior > 0:
                rt = infectati_curent / infectati_anterior
                self.rt_var.set(f"Rt: {rt:.2f}")
            else:
                self.rt_var.set("Rt: N/A")

        if len(self.istoric_date[model]['S']) > 0:
            susceptibili_initial = self.istoric_date[model]['S'][0]
            susceptibili_curent = self.istoric_date[model]['S'][-1]

            if susceptibili_initial > 0:
                attack_rate = (susceptibili_initial - susceptibili_curent) / susceptibili_initial * 100
                self.attack_rate_var.set(f"Rata de atac: {attack_rate:.1f}%")

        total_cazuri = sum(self.istoric_date[model][key][-1] for key in ['I', 'R', 'D'] if key in self.istoric_date[model])
        if model == "SEIR":
            total_cazuri += self.istoric_date[model]['E'][-1]

        decese = self.istoric_date[model]['D'][-1] if len(self.istoric_date[model]['D']) > 0 else 0

        if total_cazuri > 0:
            cfr = decese / total_cazuri * 100
            self.cfr_var.set(f"CFR observat: {cfr:.1f}%")

    def pauza_simulare(self):
        if hasattr(self, 'simulare_activa') and self.simulare_activa:
            if self.simulare_in_pauza:
                self.simulare_in_pauza = False
                self.btn_pauza.config(text=" Pauză")
                self.simuleaza_pas()  
            else:
                self.simulare_in_pauza = True
                self.btn_pauza.config(text=" Reluare")

    def opreste_simulare(self):
        self.simulare_activa = False
        self.simulare_in_pauza = False
        self.btn_start.config(state=tk.NORMAL)
        self.btn_pauza.config(state=tk.DISABLED, text="⏸ Pauză")

    def reset_simulare(self):

        if hasattr(self, 'simulare_activa'):
            self.opreste_simulare()

        self.curata_grid()

        self.r0_var.set("R₀: N/A")
        self.rt_var.set("Rt: N/A")
        self.attack_rate_var.set("Rata de atac: N/A")
        self.cfr_var.set("CFR observat: N/A")

        for model in self.istoric_date:
            for key in self.istoric_date[model]:
                self.istoric_date[model][key] = []

        self.pas_curent = 0

    def schimbare_model(self, event=None):
        model = self.model_var.get()

        if model == "SEIR":
            self.entrada_parametri['perioada_incubatie'].master.pack(fill=tk.X, pady=2)
            self.entrada_parametri['perioada_imunitate'].master.pack_forget()

            self.combo_stare['values'] = ["Susceptibil", "Expus", "Infectat", "Recuperat", "Decedat"]
        elif model == "SIRS":
            self.entrada_parametri['perioada_incubatie'].master.pack_forget()
            self.entrada_parametri['perioada_imunitate'].master.pack(fill=tk.X, pady=2)

            self.combo_stare['values'] = ["Susceptibil", "Infectat", "Recuperat", "Decedat"]
        else:  
            self.entrada_parametri['perioada_incubatie'].master.pack_forget()
            self.entrada_parametri['perioada_imunitate'].master.pack_forget()

            self.combo_stare['values'] = ["Susceptibil", "Infectat", "Recuperat", "Decedat"]

        self.seteaza_culorile()
        self.var_stare_editare.set("Infectat")
        self.actualizeaza_stare_selectata()

    def setup_tab_analiza(self):
        """Tab analiză cu scroll pentru întregul conținut"""

        main_canvas = tk.Canvas(self.tab_analiza, highlightthickness=0)
        scrollbar_v = ttk.Scrollbar(self.tab_analiza, orient="vertical", command=main_canvas.yview)
        scrollbar_h = ttk.Scrollbar(self.tab_analiza, orient="horizontal", command=main_canvas.xview)

        scrollable_frame = ttk.Frame(main_canvas)

        main_canvas.configure(yscrollcommand=scrollbar_v.set, xscrollcommand=scrollbar_h.set)

        main_canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar_v.grid(row=0, column=1, sticky="ns")
        scrollbar_h.grid(row=1, column=0, sticky="ew")

        self.tab_analiza.grid_rowconfigure(0, weight=1)
        self.tab_analiza.grid_columnconfigure(0, weight=1)

        canvas_frame = main_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")

        frame_controale = ttk.LabelFrame(scrollable_frame, text="Controale Analiză", padding="10")
        frame_controale.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(frame_controale, text=" Actualizează Grafice", 
                command=self.actualizeaza_grafice).grid(row=0, column=0, padx=5, pady=5, sticky="ew")
        ttk.Button(frame_controale, text=" Salvează Grafice", 
                command=self.salveaza_grafice).grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        ttk.Button(frame_controale, text=" Generează Raport", 
                command=self.genereaza_raport).grid(row=0, column=2, padx=5, pady=5, sticky="ew")
        ttk.Button(frame_controale, text=" Zoom Grafice", 
                command=self.toggle_zoom_grafice).grid(row=0, column=3, padx=5, pady=5, sticky="ew")

        for i in range(4):
            frame_controale.grid_columnconfigure(i, weight=1)

        ttk.Separator(scrollable_frame, orient='horizontal').pack(fill=tk.X, padx=10, pady=5)

        frame_info = ttk.LabelFrame(scrollable_frame, text="Statistici Rapide", padding="10")
        frame_info.pack(fill=tk.X, padx=10, pady=5)

        self.stats_frame = ttk.Frame(frame_info)
        self.stats_frame.pack(fill=tk.X)

        self.label_stats = ttk.Label(self.stats_frame, text="Rulați o simulare pentru a vedea statisticile", 
                                    font=('Arial', 10, 'italic'))
        self.label_stats.pack()

        frame_grafice = ttk.LabelFrame(scrollable_frame, text="Grafice Epidemiologice", padding="10")
        frame_grafice.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.grafice_height = tk.IntVar(value=8)
        self.grafice_width = tk.IntVar(value=12)

        frame_dim = ttk.Frame(frame_grafice)
        frame_dim.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(frame_dim, text="Dimensiune grafice:").pack(side=tk.LEFT, padx=5)
        ttk.Label(frame_dim, text="Lățime:").pack(side=tk.LEFT, padx=(20, 2))
        ttk.Scale(frame_dim, from_=8, to=20, variable=self.grafice_width, 
                orient=tk.HORIZONTAL, length=100, command=self.redimensioneaza_grafice).pack(side=tk.LEFT, padx=2)
        ttk.Label(frame_dim, text="Înălțime:").pack(side=tk.LEFT, padx=(10, 2))
        ttk.Scale(frame_dim, from_=6, to=16, variable=self.grafice_height, 
                orient=tk.HORIZONTAL, length=100, command=self.redimensioneaza_grafice).pack(side=tk.LEFT, padx=2)

        self.fig_analiza = plt.Figure(figsize=(self.grafice_width.get(), self.grafice_height.get()), dpi=100)
        self.fig_analiza.suptitle('Analiză Epidemiologică', fontsize=16)

        self.ax1 = self.fig_analiza.add_subplot(221)
        self.ax2 = self.fig_analiza.add_subplot(222)
        self.ax3 = self.fig_analiza.add_subplot(223)
        self.ax4 = self.fig_analiza.add_subplot(224)

        for i, ax in enumerate([self.ax1, self.ax2, self.ax3, self.ax4], 1):
            ax.text(0.5, 0.5, f'Grafic {i}\nRulați simularea și\napăsați "Actualizează Grafice"', 
                    ha='center', va='center', transform=ax.transAxes, 
                    fontsize=10, style='italic', alpha=0.7,
                    bbox=dict(boxstyle="round,pad=0.3", facecolor="lightblue", alpha=0.3))

        self.canvas_analiza = FigureCanvasTkAgg(self.fig_analiza, master=frame_grafice)
        self.canvas_analiza.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        from matplotlib.backends.backend_tkagg import NavigationToolbar2Tk
        self.toolbar_analiza = NavigationToolbar2Tk(self.canvas_analiza, frame_grafice)
        self.toolbar_analiza.update()

        frame_export = ttk.LabelFrame(scrollable_frame, text="Export și Opțiuni", padding="10")
        frame_export.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(frame_export, text=" Export Excel Complet", 
                command=self.export_excel_complet).grid(row=0, column=0, padx=5, pady=5, sticky="ew")
        ttk.Button(frame_export, text=" Export PNG HD", 
                command=self.export_png_hd).grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        ttk.Button(frame_export, text=" Export PDF Raport", 
                command=self.export_pdf_raport).grid(row=0, column=2, padx=5, pady=5, sticky="ew")

        for i in range(3):
            frame_export.grid_columnconfigure(i, weight=1)

        def configure_scroll_region(event=None):
            """Actualizează regiunea de scroll"""
            main_canvas.configure(scrollregion=main_canvas.bbox("all"))

        def on_frame_configure(event):
            """Configurează dimensiunea frame-ului scrollable"""
            canvas_width = main_canvas.winfo_width()
            main_canvas.itemconfig(canvas_frame, width=canvas_width)

        scrollable_frame.bind("<Configure>", configure_scroll_region)
        main_canvas.bind("<Configure>", on_frame_configure)

        def on_mousewheel(event):
            main_canvas.yview_scroll(int(-1*(event.delta/120)), "units")

        def bind_mousewheel(event):
            main_canvas.bind_all("<MouseWheel>", on_mousewheel)

        def unbind_mousewheel(event):
            main_canvas.unbind_all("<MouseWheel>")

        main_canvas.bind('<Enter>', bind_mousewheel)
        main_canvas.bind('<Leave>', unbind_mousewheel)

        self.canvas_analiza.draw()

        print("Tab Analiză cu scroll configurat cu succes!")

    def setup_grafice_cu_scroll(self, parent_frame):
        """Doar zona graficelor cu scroll"""

        canvas_grafice = tk.Canvas(parent_frame, highlightthickness=0)
        scrollbar_v = ttk.Scrollbar(parent_frame, orient="vertical", command=canvas_grafice.yview)
        scrollbar_h = ttk.Scrollbar(parent_frame, orient="horizontal", command=canvas_grafice.xview)

        frame_grafice_scroll = ttk.Frame(canvas_grafice)

        canvas_grafice.configure(yscrollcommand=scrollbar_v.set, xscrollcommand=scrollbar_h.set)

        canvas_grafice.grid(row=0, column=0, sticky="nsew")
        scrollbar_v.grid(row=0, column=1, sticky="ns")
        scrollbar_h.grid(row=1, column=0, sticky="ew")

        parent_frame.grid_rowconfigure(0, weight=1)
        parent_frame.grid_columnconfigure(0, weight=1)

        canvas_frame = canvas_grafice.create_window((0, 0), window=frame_grafice_scroll, anchor="nw")

        self.fig_analiza = plt.Figure(figsize=(16, 12), dpi=100)  
        self.fig_analiza.suptitle('Analiză Epidemiologică Detaliată', fontsize=18)

        self.ax1 = self.fig_analiza.add_subplot(321)  
        self.ax2 = self.fig_analiza.add_subplot(322)
        self.ax3 = self.fig_analiza.add_subplot(323)
        self.ax4 = self.fig_analiza.add_subplot(324)
        self.ax5 = self.fig_analiza.add_subplot(325)  
        self.ax6 = self.fig_analiza.add_subplot(326)  

        self.canvas_analiza = FigureCanvasTkAgg(self.fig_analiza, master=frame_grafice_scroll)
        self.canvas_analiza.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        def configure_scroll_grafice(event=None):
            canvas_grafice.configure(scrollregion=canvas_grafice.bbox("all"))

        frame_grafice_scroll.bind("<Configure>", configure_scroll_grafice)

        def scroll_grafice(event):
            canvas_grafice.yview_scroll(int(-1*(event.delta/120)), "units")

        canvas_grafice.bind_all("<MouseWheel>", scroll_grafice)

        return frame_grafice_scroll

    def toggle_zoom_grafice(self):
        """Comută între dimensiuni normale și mărire"""
        if hasattr(self, '_grafice_marite'):

            self.fig_analiza.set_size_inches(12, 8)
            self._grafice_marite = False
            tip = "normal"
        else:

            self.fig_analiza.set_size_inches(16, 12)
            self._grafice_marite = True
            tip = "mărit"

        self.canvas_analiza.draw()
        messagebox.showinfo("Zoom", f"Graficele sunt acum în mod {tip}")

    def redimensioneaza_grafice(self, event=None):
        """Redimensionează graficele pe baza slider-elor"""
        new_width = self.grafice_width.get()
        new_height = self.grafice_height.get()

        self.fig_analiza.set_size_inches(new_width, new_height)
        self.canvas_analiza.draw()

    def actualizeaza_statistici_rapide(self):
        """Actualizează statisticile rapide din frame_info"""
        model = self.model_var.get()

        if not self.istoric_date[model]['S']:
            stats_text = "Nu există date disponibile"
        else:

            total_pop = self.grid.size
            infectati_peak = max(self.istoric_date[model]['I']) if self.istoric_date[model]['I'] else 0
            total_cazuri = (infectati_peak + 
                        max(self.istoric_date[model]['R']) + 
                        max(self.istoric_date[model]['D']))

            stats_text = f""" Peak infectați: {infectati_peak} |  Total cazuri: {total_cazuri} | 
     Rata atac: {(total_cazuri/total_pop)*100:.1f}% |  Decese: {max(self.istoric_date[model]['D'])}"""

        self.label_stats.config(text=stats_text)

    def export_excel_complet(self):
        """Export complet în Excel cu multiple sheet-uri"""
        messagebox.showinfo("Export Excel", "Funcționalitate în dezvoltare - va exporta date complete")

    def export_png_hd(self):
        """Export PNG în rezoluție înaltă"""
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png")],
            title="Salvează graficele HD"
        )

        if file_path:
            self.fig_analiza.savefig(file_path, dpi=300, bbox_inches='tight', 
                                    facecolor='white', edgecolor='none')
            messagebox.showinfo("Succes", "Graficele HD au fost salvate!")

    def export_pdf_raport(self):
        """Export PDF cu raport complet"""
        messagebox.showinfo("Export PDF", "Funcționalitate în dezvoltare - va genera raport PDF complet")

    def actualizeaza_grafice(self):
        model = self.model_var.get()

        if not self.istoric_date[model]['S']:
            messagebox.showinfo("Info", "Nu există date de analizat. Rulați o simulare mai întâi.")
            return

        for ax in [self.ax1, self.ax2, self.ax3, self.ax4]:
            ax.clear()

        self.ax1.set_title('Evoluția temporală a populației')
        self.ax1.set_xlabel('Zile')
        self.ax1.set_ylabel('Număr de persoane')

        zile = range(len(self.istoric_date[model]['S']))

        self.ax1.plot(zile, self.istoric_date[model]['S'], 'b-', label='Susceptibili', linewidth=2)
        if model == "SEIR":
            self.ax1.plot(zile, self.istoric_date[model]['E'], 'orange', label='Expuși', linewidth=2)
        self.ax1.plot(zile, self.istoric_date[model]['I'], 'r-', label='Infectați', linewidth=2)
        self.ax1.plot(zile, self.istoric_date[model]['R'], 'g-', label='Recuperați', linewidth=2)
        self.ax1.plot(zile, self.istoric_date[model]['D'], 'k-', label='Decedați', linewidth=2)

        self.ax1.legend(loc='best')
        self.ax1.grid(True, alpha=0.3)

        self.ax2.set_title('Curba epidemică - Cazuri noi zilnice')
        self.ax2.set_xlabel('Zile')
        self.ax2.set_ylabel('Cazuri noi')

        if model == "SEIR":
            cazuri_noi = [0]
            for i in range(1, len(self.istoric_date[model]['E'])):
                noi = max(0, self.istoric_date[model]['E'][i] - self.istoric_date[model]['E'][i-1] + 
                         self.istoric_date[model]['I'][i] - self.istoric_date[model]['I'][i-1])
                cazuri_noi.append(noi)
        else:
            cazuri_noi = [0]
            for i in range(1, len(self.istoric_date[model]['I'])):
                noi = max(0, self.istoric_date[model]['I'][i] - self.istoric_date[model]['I'][i-1] + 
                         self.istoric_date[model]['R'][i] - self.istoric_date[model]['R'][i-1] + 
                         self.istoric_date[model]['D'][i] - self.istoric_date[model]['D'][i-1])
                cazuri_noi.append(noi)

        self.ax2.bar(zile, cazuri_noi, color='red', alpha=0.7)

        if len(cazuri_noi) > 7:
            from scipy.ndimage import gaussian_filter1d
            trend = gaussian_filter1d(cazuri_noi, sigma=3)
            self.ax2.plot(zile, trend, 'k-', linewidth=2, label='Trend')
            self.ax2.legend()

        self.ax2.grid(True, alpha=0.3)

        self.ax3.set_title('Numărul de reproducere efectiv (Rt)')
        self.ax3.set_xlabel('Zile')
        self.ax3.set_ylabel('Rt')

        rt_values = []
        for i in range(1, len(self.istoric_date[model]['I'])):
            if self.istoric_date[model]['I'][i-1] > 0:
                rt = self.istoric_date[model]['I'][i] / self.istoric_date[model]['I'][i-1]
                rt_values.append(rt)
            else:
                rt_values.append(0)

        if rt_values:
            self.ax3.plot(range(1, len(rt_values) + 1), rt_values, 'b-', linewidth=2)
            self.ax3.axhline(y=1, color='r', linestyle='--', label='Rt = 1')
            self.ax3.fill_between(range(1, len(rt_values) + 1), rt_values, 1, 
                                 where=[x > 1 for x in rt_values], 
                                 color='red', alpha=0.3, label='Creștere epidemică')
            self.ax3.fill_between(range(1, len(rt_values) + 1), rt_values, 1, 
                                 where=[x <= 1 for x in rt_values], 
                                 color='green', alpha=0.3, label='Scădere epidemică')
            self.ax3.legend()

        self.ax3.grid(True, alpha=0.3)
        self.ax3.set_ylim(0, max(3, max(rt_values) * 1.1) if rt_values else 3)

        self.ax4.set_title('Analiză mortalitate și fatalitate')
        self.ax4.set_xlabel('Zile')
        self.ax4.set_ylabel('Rate (%)')

        cfr_values = []
        mortality_rate = []

        for i in range(len(self.istoric_date[model]['D'])):

            total_cazuri = self.istoric_date[model]['I'][i] + self.istoric_date[model]['R'][i] + self.istoric_date[model]['D'][i]
            if model == "SEIR" and i < len(self.istoric_date[model]['E']):
                total_cazuri += self.istoric_date[model]['E'][i]

            if total_cazuri > 0:
                cfr = self.istoric_date[model]['D'][i] / total_cazuri * 100
                cfr_values.append(cfr)
            else:
                cfr_values.append(0)

            total_pop = self.grid.size
            mort_rate = self.istoric_date[model]['D'][i] / total_pop * 100
            mortality_rate.append(mort_rate)

        self.ax4.plot(zile, cfr_values, 'r-', label='CFR (%)', linewidth=2)
        self.ax4.plot(zile, mortality_rate, 'k-', label='Mortalitate totală (%)', linewidth=2)
        self.ax4.legend()
        self.ax4.grid(True, alpha=0.3)

        self.fig_analiza.tight_layout()
        self.canvas_analiza.draw()

    def salveaza_grafice(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("PDF files", "*.pdf"), ("All files", "*.*")],
            title="Salvează graficele"
        )

        if file_path:
            self.fig_analiza.savefig(file_path, dpi=300, bbox_inches='tight')
            messagebox.showinfo("Succes", "Graficele au fost salvate cu succes!")

    def genereaza_raport(self):
        model = self.model_var.get()

        if not self.istoric_date[model]['S']:
            messagebox.showinfo("Info", "Nu există date pentru raport. Rulați o simulare mai întâi.")
            return

        total_pop = self.grid.size
        susceptibili_final = self.istoric_date[model]['S'][-1]
        infectati_final = self.istoric_date[model]['I'][-1]
        recuperati_final = self.istoric_date[model]['R'][-1]
        decese_final = self.istoric_date[model]['D'][-1]

        if model == "SEIR":
            expusi_final = self.istoric_date[model]['E'][-1]

        susceptibili_initial = self.istoric_date[model]['S'][0]
        attack_rate = (susceptibili_initial - susceptibili_final) / susceptibili_initial * 100

        total_cazuri = infectati_final + recuperati_final + decese_final
        if model == "SEIR":
            total_cazuri += expusi_final

        cfr = decese_final / total_cazuri * 100 if total_cazuri > 0 else 0

        peak_infectati = max(self.istoric_date[model]['I'])
        peak_zi = self.istoric_date[model]['I'].index(peak_infectati)

        raport = f"""
RAPORT EPIDEMIOLOGIC
====================

Data: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Model utilizat: {model}

PARAMETRI SIMULARE
------------------
- Dimensiune populatie: {total_pop} persoane
- Probabilitate transmitere: {self.param_simulare['probabilitate_transmitere']}
- Perioada infectioasa: {self.param_simulare['perioada_infectioasa']} zile
- Rata mortalitatii: {self.param_simulare['rata_mortalitate']}
- Durata simularii: {len(self.istoric_date[model]['S'])} zile

REZULTATE FINALE
----------------
- Susceptibili: {susceptibili_final} ({susceptibili_final/total_pop*100:.1f}%)
{"- Expusi: " + str(expusi_final) + f" ({expusi_final/total_pop*100:.1f}%)" if model == "SEIR" else ""}
- Infectati: {infectati_final} ({infectati_final/total_pop*100:.1f}%)
- Recuperati: {recuperati_final} ({recuperati_final/total_pop*100:.1f}%)
- Decese: {decese_final} ({decese_final/total_pop*100:.1f}%)

INDICATORI CHEIE
----------------
- Rata de atac: {attack_rate:.1f}%
- Rata fatalitatii cazurilor (CFR): {cfr:.1f}%
- R0 estimat: {float(self.r0_var.get().split(': ')[1]):.2f}
- Peak infectati: {peak_infectati} persoane (ziua {peak_zi})

CONCLUZII
---------
"""

        if attack_rate > 50:
            raport += "- Epidemie majora cu impact semnificativ asupra populatiei\n"
        elif attack_rate > 25:
            raport += "- Epidemie moderata cu raspandire substantiala\n"
        else:
            raport += "- Epidemie limitata cu impact redus\n"

        if cfr > 5:
            raport += "- Mortalitate ridicata - necesita interventii urgente\n"
        elif cfr > 1:
            raport += "- Mortalitate moderata - monitorizare atenta necesara\n"
        else:
            raport += "- Mortalitate scazuta\n"

        if float(self.r0_var.get().split(': ')[1]) > 2:
            raport += "- Transmisibilitate ridicata - masuri de control strict necesare\n"

        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            title="Salvează raportul"
        )

        if file_path:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(raport)
            messagebox.showinfo("Succes", "Raportul a fost salvat cu succes!")

    def setup_tab_scenarii(self):

        frame_scenarii = ttk.Frame(self.tab_scenarii)
        frame_scenarii.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        frame_stanga = ttk.Frame(frame_scenarii)
        frame_stanga.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        ttk.Label(frame_stanga, text="Scenarii predefinite", font=('Arial', 12, 'bold')).pack(pady=5)

        self.lista_scenarii = tk.Listbox(frame_stanga, height=10, width=30)
        self.lista_scenarii.pack(fill=tk.BOTH, expand=True, pady=5)

        for nume_scenariu in self.scenarii_predefinite:
            self.lista_scenarii.insert(tk.END, nume_scenariu)

        self.lista_scenarii.bind('<<ListboxSelect>>', self.selecteaza_scenariu)

        frame_butoane_scenarii = ttk.Frame(frame_stanga)
        frame_butoane_scenarii.pack(fill=tk.X, pady=5)

        ttk.Button(frame_butoane_scenarii, text="Încarcă Scenariu", 
                  command=self.incarca_scenariu).pack(fill=tk.X, pady=2)
        ttk.Button(frame_butoane_scenarii, text="Salvează Scenariu Curent", 
                  command=self.salveaza_scenariu).pack(fill=tk.X, pady=2)
        ttk.Button(frame_butoane_scenarii, text="Compară Scenarii", 
                  command=self.compara_scenarii).pack(fill=tk.X, pady=2)

        frame_dreapta = ttk.Frame(frame_scenarii)
        frame_dreapta.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.frame_detalii = ttk.LabelFrame(frame_dreapta, text="Detalii scenariu")
        self.frame_detalii.pack(fill=tk.X, pady=5)

        self.text_detalii = tk.Text(self.frame_detalii, height=10, width=50)
        self.text_detalii.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.frame_comparatie = ttk.LabelFrame(frame_dreapta, text="Analiză comparativă")
        self.frame_comparatie.pack(fill=tk.BOTH, expand=True, pady=5)

        self.fig_comparatie = plt.Figure(figsize=(10, 6), dpi=100)
        self.canvas_comparatie = FigureCanvasTkAgg(self.fig_comparatie, master=self.frame_comparatie)
        self.canvas_comparatie.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def selecteaza_scenariu(self, event):
        selection = self.lista_scenarii.curselection()
        if selection:
            nume_scenariu = self.lista_scenarii.get(selection[0])
            scenariu = self.scenarii_predefinite.get(nume_scenariu, {})

            self.text_detalii.delete('1.0', tk.END)
            detalii = f"""Nume: {nume_scenariu}
Descriere: {scenariu.get('descriere', 'N/A')}

Parametri:
- Model: {scenariu.get('model', 'N/A')}
- Dimensiune grid: {scenariu.get('latime', 'N/A')} x {scenariu.get('inaltime', 'N/A')}
- Infecție inițială: {scenariu.get('infectie_initiala', 'N/A') * 100:.1f}%
- Probabilitate transmitere: {scenariu.get('prob_transmitere', 'N/A')}
- Perioada infecțioasă: {scenariu.get('perioada_infectioasa', 'N/A')} zile
- Rata mortalității: {scenariu.get('mortalitate', 'N/A') * 100:.1f}%
"""
            self.text_detalii.insert('1.0', detalii)

    def incarca_scenariu(self):
        selection = self.lista_scenarii.curselection()
        if not selection:
            messagebox.showwarning("Atenție", "Selectați un scenariu din listă!")
            return

        nume_scenariu = self.lista_scenarii.get(selection[0])
        scenariu = self.scenarii_predefinite.get(nume_scenariu, {})

        self.entrada_parametri['latime_grid'].delete(0, tk.END)
        self.entrada_parametri['latime_grid'].insert(0, str(scenariu.get('latime', 100)))

        self.entrada_parametri['inaltime_grid'].delete(0, tk.END)
        self.entrada_parametri['inaltime_grid'].insert(0, str(scenariu.get('inaltime', 100)))

        self.entrada_parametri['probabilitate_transmitere'].delete(0, tk.END)
        self.entrada_parametri['probabilitate_transmitere'].insert(0, str(scenariu.get('prob_transmitere', 0.3)))

        self.entrada_parametri['perioada_infectioasa'].delete(0, tk.END)
        self.entrada_parametri['perioada_infectioasa'].insert(0, str(scenariu.get('perioada_infectioasa', 10)))

        self.entrada_parametri['rata_mortalitate'].delete(0, tk.END)
        self.entrada_parametri['rata_mortalitate'].insert(0, str(scenariu.get('mortalitate', 0.02)))

        self.model_var.set(scenariu.get('model', 'SEIR'))
        self.schimbare_model()

        self.reset_simulare()
        self.latime_grid = scenariu.get('latime', 100)
        self.inaltime_grid = scenariu.get('inaltime', 100)
        self.grid = np.zeros((self.inaltime_grid, self.latime_grid), dtype=int)
        self.timer = np.zeros((self.inaltime_grid, self.latime_grid), dtype=int)

        fractie = scenariu.get('infectie_initiala', 0.01)
        mask = np.random.random(self.grid.shape) < fractie
        if self.model_var.get() == "SEIR":
            self.grid[mask] = 2  
        else:
            self.grid[mask] = 1  

        self.deseneaza_grid()
        self.actualizeaza_statistici()

        self.notebook.select(0)

        messagebox.showinfo("Succes", f"Scenariul '{nume_scenariu}' a fost încărcat!")

    def salveaza_scenariu(self):

        dialog = tk.Toplevel(self)
        dialog.title("Salvează Scenariu")
        dialog.geometry("400x300")

        ttk.Label(dialog, text="Nume scenariu:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        entry_nume = ttk.Entry(dialog, width=30)
        entry_nume.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(dialog, text="Descriere:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.NW)
        text_descriere = tk.Text(dialog, width=30, height=5)
        text_descriere.grid(row=1, column=1, padx=5, pady=5)

        def salveaza():
            nume = entry_nume.get()
            if not nume:
                messagebox.showwarning("Atenție", "Introduceți un nume pentru scenariu!")
                return

            descriere = text_descriere.get('1.0', tk.END).strip()

            scenariu_nou = {
                'descriere': descriere,
                'model': self.model_var.get(),
                'latime': int(self.entrada_parametri['latime_grid'].get()),
                'inaltime': int(self.entrada_parametri['inaltime_grid'].get()),
                'infectie_initiala': np.sum(self.grid > 0) / self.grid.size,
                'prob_transmitere': float(self.entrada_parametri['probabilitate_transmitere'].get()),
                'perioada_infectioasa': int(self.entrada_parametri['perioada_infectioasa'].get()),
                'mortalitate': float(self.entrada_parametri['rata_mortalitate'].get())
            }

            self.scenarii_predefinite[nume] = scenariu_nou
            self.lista_scenarii.insert(tk.END, nume)

            self.salveaza_scenarii_fisier()

            dialog.destroy()
            messagebox.showinfo("Succes", f"Scenariul '{nume}' a fost salvat!")

        ttk.Button(dialog, text="Salvează", command=salveaza).grid(row=2, column=1, padx=5, pady=20)

    def salveaza_scenarii_fisier(self):
        try:
            with open('scenarii_epidemie.json', 'w', encoding='utf-8') as f:
                json.dump(self.scenarii_predefinite, f, indent=4)
        except Exception as e:
            print(f"Eroare la salvarea scenariilor: {e}")

    def incarca_scenarii_fisier(self):
        try:
            with open('scenarii_epidemie.json', 'r', encoding='utf-8') as f:
                scenarii_salvate = json.load(f)
                self.scenarii_predefinite.update(scenarii_salvate)

                self.lista_scenarii.delete(0, tk.END)
                for nume in self.scenarii_predefinite:
                    self.lista_scenarii.insert(tk.END, nume)
        except FileNotFoundError:
            pass
        except Exception as e:
            print(f"Eroare la încărcarea scenariilor: {e}")

    def compara_scenarii(self):

        dialog = tk.Toplevel(self)
        dialog.title("Compară Scenarii")
        dialog.geometry("400x300")

        ttk.Label(dialog, text="Selectați scenariile pentru comparație:").pack(pady=10)

        frame_selectii = ttk.Frame(dialog)
        frame_selectii.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        var_scenarii = {}
        for nume in self.scenarii_predefinite:
            var = tk.BooleanVar()
            ttk.Checkbutton(frame_selectii, text=nume, variable=var).pack(anchor=tk.W, pady=2)
            var_scenarii[nume] = var

        def ruleaza_comparatie():
            scenarii_selectate = [nume for nume, var in var_scenarii.items() if var.get()]

            if len(scenarii_selectate) < 2:
                messagebox.showwarning("Atenție", "Selectați cel puțin 2 scenarii pentru comparație!")
                return

            dialog.destroy()
            self.efectueaza_comparatie(scenarii_selectate)

        ttk.Button(dialog, text="Compară", command=ruleaza_comparatie).pack(pady=10)

    def efectueaza_comparatie(self, scenarii_selectate):

        self.fig_comparatie.clear()

        ax1 = self.fig_comparatie.add_subplot(221)
        ax2 = self.fig_comparatie.add_subplot(222)
        ax3 = self.fig_comparatie.add_subplot(223)
        ax4 = self.fig_comparatie.add_subplot(224)

        date_comparatie = {}

        for nume_scenariu in scenarii_selectate:
            scenariu = self.scenarii_predefinite[nume_scenariu]

            rezultate = self.simuleaza_scenariu_rapid(scenariu)
            date_comparatie[nume_scenariu] = rezultate

        ax1.set_title('Peak Infectați')
        nume_scenarii = list(date_comparatie.keys())
        peak_values = [date_comparatie[nume]['peak_infectati'] for nume in nume_scenarii]
        ax1.bar(nume_scenarii, peak_values)
        ax1.set_ylabel('Număr maxim infectați')
        plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45)

        ax2.set_title('Rata de Atac Finală')
        attack_rates = [date_comparatie[nume]['attack_rate'] for nume in nume_scenarii]
        ax2.bar(nume_scenarii, attack_rates)
        ax2.set_ylabel('Rata de atac (%)')
        plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45)

        ax3.set_title('Mortalitate Totală')
        mortality = [date_comparatie[nume]['mortalitate_totala'] for nume in nume_scenarii]
        ax3.bar(nume_scenarii, mortality)
        ax3.set_ylabel('Decese totale (%)')
        plt.setp(ax3.xaxis.get_majorticklabels(), rotation=45)

        ax4.set_title('Durata Epidemiei')
        durata = [date_comparatie[nume]['durata_epidemie'] for nume in nume_scenarii]
        ax4.bar(nume_scenarii, durata)
        ax4.set_ylabel('Zile')
        plt.setp(ax4.xaxis.get_majorticklabels(), rotation=45)

        self.fig_comparatie.tight_layout()
        self.canvas_comparatie.draw()

    def simuleaza_scenariu_rapid(self, scenariu):

        latime = scenariu['latime']
        inaltime = scenariu['inaltime']
        grid = np.zeros((inaltime, latime), dtype=int)
        timer = np.zeros((inaltime, latime), dtype=int)

        mask = np.random.random(grid.shape) < scenariu['infectie_initiala']
        if scenariu['model'] == "SEIR":
            grid[mask] = 2
        else:
            grid[mask] = 1

        beta = scenariu['prob_transmitere']
        perioada_inf = scenariu['perioada_infectioasa']
        mortalitate = scenariu['mortalitate']

        total_pop = grid.size
        susceptibili_initial = np.sum(grid == 0)
        peak_infectati = 0
        zile_simulate = 0

        max_zile = 365  

        while zile_simulate < max_zile:

            if scenariu['model'] == "SEIR":
                if np.sum(grid == 1) == 0 and np.sum(grid == 2) == 0:
                    break
            else:
                if np.sum(grid == 1) == 0:
                    break

            if scenariu['model'] == "SEIR":
                infectati_curent = np.sum(grid == 2)
            else:
                infectati_curent = np.sum(grid == 1)

            peak_infectati = max(peak_infectati, infectati_curent)
            zile_simulate += 1

        susceptibili_final = np.sum(grid == 0)
        decese_final = np.sum(grid == 4) if scenariu['model'] == "SEIR" else np.sum(grid == 3)

        rezultate = {
            'peak_infectati': peak_infectati,
            'attack_rate': (susceptibili_initial - susceptibili_final) / susceptibili_initial * 100,
            'mortalitate_totala': decese_final / total_pop * 100,
            'durata_epidemie': zile_simulate
        }

        return rezultate

    def create_tooltip(self, widget, text):
        def on_enter(event):
            tooltip = tk.Toplevel()
            tooltip.wm_overrideredirect(True)
            tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")
            label = tk.Label(tooltip, text=text, background="#ffffe0", 
                           relief=tk.SOLID, borderwidth=1)
            label.pack()
            widget.tooltip = tooltip

        def on_leave(event):
            if hasattr(widget, 'tooltip'):
                widget.tooltip.destroy()
                del widget.tooltip

        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)

    def export_date(self):
        model = self.model_var.get()

        if not self.istoric_date[model]['S']:
            messagebox.showinfo("Info", "Nu există date de exportat. Rulați o simulare mai întâi.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("Excel files", "*.xlsx"), ("All files", "*.*")],
            title="Exportă date simulare"
        )

        if not file_path:
            return

        try:

            data = {'Zi': list(range(len(self.istoric_date[model]['S'])))}

            data['Susceptibili'] = self.istoric_date[model]['S']
            if model == "SEIR":
                data['Expusi'] = self.istoric_date[model]['E']
            data['Infectati'] = self.istoric_date[model]['I']
            data['Recuperati'] = self.istoric_date[model]['R']
            data['Decedati'] = self.istoric_date[model]['D']

            if file_path.endswith('.xlsx'):

                import pandas as pd
                df = pd.DataFrame(data)
                df.to_excel(file_path, index=False, sheet_name='Date Simulare')

                with pd.ExcelWriter(file_path, mode='a') as writer:
                    params_df = pd.DataFrame([self.param_simulare])
                    params_df.to_excel(writer, sheet_name='Parametri', index=False)
            else:

                with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)

                    writer.writerow(data.keys())

                    for i in range(len(data['Zi'])):
                        row = [data[key][i] for key in data.keys()]
                        writer.writerow(row)

            messagebox.showinfo("Succes", "Datele au fost exportate cu succes!")

        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la exportul datelor: {str(e)}")

    def adauga_meniu(self):
        self.menubar = tk.Menu(self)

        menu_fisier = tk.Menu(self.menubar, tearoff=0)
        menu_fisier.add_command(label="Salvează Configurație", command=self.salveaza_configuratie)
        menu_fisier.add_command(label="Încarcă Configurație", command=self.incarca_configuratie)
        menu_fisier.add_separator()
        menu_fisier.add_command(label="Export Date CSV", command=self.export_date)
        menu_fisier.add_command(label="Export Imagine", command=self.export_imagine)
        menu_fisier.add_separator()
        menu_fisier.add_command(label="Ieșire", command=self.quit)
        self.menubar.add_cascade(label="Fișier", menu=menu_fisier)

        menu_simulare = tk.Menu(self.menubar, tearoff=0)
        menu_simulare.add_command(label="Start", command=self.start_simulare)
        menu_simulare.add_command(label="Pauză/Reluare", command=self.pauza_simulare)
        menu_simulare.add_command(label="Reset", command=self.reset_simulare)
        self.menubar.add_cascade(label="Simulare", menu=menu_simulare)

        menu_instrumente = tk.Menu(self.menubar, tearoff=0)
        menu_instrumente.add_command(label="Calculator R0", command=self.deschide_calculator_r0)
        menu_instrumente.add_command(label="Estimare Parametri", command=self.deschide_estimare_parametri)
        self.menubar.add_cascade(label="Instrumente", menu=menu_instrumente)

        menu_ajutor = tk.Menu(self.menubar, tearoff=0)
        menu_ajutor.add_command(label="Manual Utilizare", command=self.afiseaza_manual)
        menu_ajutor.add_command(label="Despre", command=self.afiseaza_despre)
        self.menubar.add_cascade(label="Ajutor", menu=menu_ajutor)

        self.config(menu=self.menubar)

    def salveaza_configuratie(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            title="Salvează configurația"
        )

        if file_path:
            config = {
                'model': self.model_var.get(),
                'parametri': {key: entry.get() for key, entry in self.entrada_parametri.items()},
                'grid_state': self.grid.tolist(),
                'timer_state': self.timer.tolist()
            }

            with open(file_path, 'w') as f:
                json.dump(config, f, indent=4)

            messagebox.showinfo("Succes", "Configurația a fost salvată!")

    def incarca_configuratie(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            title="Încarcă configurația"
        )

        if file_path:
            try:
                with open(file_path, 'r') as f:
                    config = json.load(f)

                self.model_var.set(config['model'])
                self.schimbare_model()

                for key, value in config['parametri'].items():
                    if key in self.entrada_parametri:
                        self.entrada_parametri[key].delete(0, tk.END)
                        self.entrada_parametri[key].insert(0, value)

                self.grid = np.array(config['grid_state'])
                self.timer = np.array(config['timer_state'])
                self.inaltime_grid, self.latime_grid = self.grid.shape

                self.seteaza_culorile()
                self.deseneaza_grid()
                self.actualizeaza_statistici()

                messagebox.showinfo("Succes", "Configurația a fost încărcată!")
            except Exception as e:
                messagebox.showerror("Eroare", f"Eroare la încărcarea configurației: {str(e)}")

    def export_imagine(self):

        fig = plt.figure(figsize=(10, 10))
        ax = fig.add_subplot(111)

        if self.model_var.get() == "SEIR":
            cmap = ListedColormap(['#3498db', '#f39c12', '#e74c3c', '#2ecc71', '#7f8c8d'])
        else:
            cmap = ListedColormap(['#3498db', '#e74c3c', '#2ecc71', '#7f8c8d'])

        im = ax.imshow(self.grid, cmap=cmap, aspect='equal')

        from matplotlib.patches import Patch
        if self.model_var.get() == "SEIR":
            legend_elements = [
                Patch(facecolor='#3498db', label='Susceptibili'),
                Patch(facecolor='#f39c12', label='Expuși'),
                Patch(facecolor='#e74c3c', label='Infectați'),
                Patch(facecolor='#2ecc71', label='Recuperați'),
                Patch(facecolor='#7f8c8d', label='Decedați')
            ]
        else:
            legend_elements = [
                Patch(facecolor='#3498db', label='Susceptibili'),
                Patch(facecolor='#e74c3c', label='Infectați'),
                Patch(facecolor='#2ecc71', label='Recuperați'),
                Patch(facecolor='#7f8c8d', label='Decedați')
            ]

        ax.legend(handles=legend_elements, loc='upper right', bbox_to_anchor=(1.15, 1))
        ax.set_title(f'Starea epidemiei - Model {self.model_var.get()} - Ziua {self.pas_curent}')

        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("PDF files", "*.pdf"), ("All files", "*.*")],
            title="Salvează imaginea"
        )

        if file_path:
            fig.savefig(file_path, dpi=300, bbox_inches='tight')
            plt.close(fig)
            messagebox.showinfo("Succes", "Imaginea a fost salvată!")

    def deschide_calculator_r0(self):
        dialog = tk.Toplevel(self)
        dialog.title("Calculator R₀")
        dialog.geometry("400x300")

        ttk.Label(dialog, text="Calculator pentru numărul de reproducere de bază (R₀)", 
                 font=('Arial', 12, 'bold')).pack(pady=10)

        frame_params = ttk.Frame(dialog)
        frame_params.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        ttk.Label(frame_params, text="Rata de transmitere (β):").grid(row=0, column=0, sticky=tk.W, pady=5)
        var_beta = tk.DoubleVar(value=0.3)
        ttk.Entry(frame_params, textvariable=var_beta, width=10).grid(row=0, column=1, pady=5)

        ttk.Label(frame_params, text="Perioada infecțioasă (τ):").grid(row=1, column=0, sticky=tk.W, pady=5)
        var_tau = tk.IntVar(value=10)
        ttk.Entry(frame_params, textvariable=var_tau, width=10).grid(row=1, column=1, pady=5)

        ttk.Label(frame_params, text="Număr mediu de contacte (c):").grid(row=2, column=0, sticky=tk.W, pady=5)
        var_c = tk.IntVar(value=8)
        ttk.Entry(frame_params, textvariable=var_c, width=10).grid(row=2, column=1, pady=5)

        result_var = tk.StringVar(value="R₀ = ?")
        result_label = ttk.Label(frame_params, textvariable=result_var, font=('Arial', 14, 'bold'))
        result_label.grid(row=3, column=0, columnspan=2, pady=20)

        def calculeaza():
            beta = var_beta.get()
            tau = var_tau.get()
            c = var_c.get()
            r0 = beta * tau * c
            result_var.set(f"R₀ = {r0:.2f}")

            if r0 < 1:
                interpretare = "Epidemia se va stinge natural"
                culoare = "green"
            elif r0 < 2:
                interpretare = "Răspândire lentă"
                culoare = "orange"
            else:
                interpretare = "Răspândire rapidă"
                culoare = "red"

            result_label.config(foreground=culoare)
            ttk.Label(frame_params, text=interpretare, foreground=culoare).grid(row=4, column=0, columnspan=2)

        ttk.Button(dialog, text="Calculează", command=calculeaza).pack(pady=10)

        info_text = """
Formula: R₀ = β × τ × c

Unde:
- β = probabilitatea de transmitere per contact
- τ = perioada infecțioasă (zile)
- c = numărul mediu de contacte

Interpretare:
- R₀ < 1: Epidemia se stinge
- R₀ > 1: Epidemia se răspândește
- R₀ > 2: Răspândire rapidă
        """
        ttk.Label(dialog, text=info_text, justify=tk.LEFT).pack(padx=20, pady=10)

    def deschide_estimare_parametri(self):
        dialog = tk.Toplevel(self)
        dialog.title("Estimare Parametri Epidemiologici")
        dialog.geometry("500x400")

        ttk.Label(dialog, text="Estimare parametri din date reale", 
                 font=('Arial', 12, 'bold')).pack(pady=10)

        notebook = ttk.Notebook(dialog)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        tab_dublare = ttk.Frame(notebook)
        notebook.add(tab_dublare, text="Din Rata de Dublare")

        ttk.Label(tab_dublare, text="Timp de dublare (zile):").grid(row=0, column=0, padx=10, pady=10)
        var_dublare = tk.DoubleVar(value=3)
        ttk.Entry(tab_dublare, textvariable=var_dublare, width=10).grid(row=0, column=1, padx=10, pady=10)

        ttk.Label(tab_dublare, text="Perioada infecțioasă (zile):").grid(row=1, column=0, padx=10, pady=10)
        var_perioada = tk.IntVar(value=10)
        ttk.Entry(tab_dublare, textvariable=var_perioada, width=10).grid(row=1, column=1, padx=10, pady=10)

        result_dublare = tk.StringVar()
        ttk.Label(tab_dublare, textvariable=result_dublare, font=('Arial', 11)).grid(row=3, column=0, columnspan=2, pady=20)

        def calculeaza_din_dublare():
            td = var_dublare.get()
            tau = var_perioada.get()

            import math
            r0 = 1 + (math.log(2) * tau) / td
            beta = r0 / (tau * 8)  

            result_dublare.set(f"R₀ estimat: {r0:.2f}\nβ estimat: {beta:.3f}")

        ttk.Button(tab_dublare, text="Calculează", command=calculeaza_din_dublare).grid(row=2, column=0, columnspan=2, pady=10)

        tab_cfr = ttk.Frame(notebook)
        notebook.add(tab_cfr, text="Din Date Mortalitate")

        ttk.Label(tab_cfr, text="Total cazuri confirmate:").grid(row=0, column=0, padx=10, pady=10)
        var_cazuri = tk.IntVar(value=1000)
        ttk.Entry(tab_cfr, textvariable=var_cazuri, width=15).grid(row=0, column=1, padx=10, pady=10)

        ttk.Label(tab_cfr, text="Total decese:").grid(row=1, column=0, padx=10, pady=10)
        var_decese = tk.IntVar(value=20)
        ttk.Entry(tab_cfr, textvariable=var_decese, width=15).grid(row=1, column=1, padx=10, pady=10)

        ttk.Label(tab_cfr, text="Zile de la primul caz:").grid(row=2, column=0, padx=10, pady=10)
        var_zile = tk.IntVar(value=30)
        ttk.Entry(tab_cfr, textvariable=var_zile, width=15).grid(row=2, column=1, padx=10, pady=10)

        result_cfr = tk.StringVar()
        ttk.Label(tab_cfr, textvariable=result_cfr, font=('Arial', 11)).grid(row=4, column=0, columnspan=2, pady=20)

        def calculeaza_cfr():
            cazuri = var_cazuri.get()
            decese = var_decese.get()
            zile = var_zile.get()

            cfr = decese / cazuri * 100
            ifr_estimat = cfr / 10  

            result_cfr.set(f"CFR: {cfr:.2f}%\nIFR estimat: {ifr_estimat:.3f}%\nRata mortalitate sugerată: {ifr_estimat/100:.4f}")

        ttk.Button(tab_cfr, text="Calculează", command=calculeaza_cfr).grid(row=3, column=0, columnspan=2, pady=10)

    def afiseaza_manual(self):
        dialog = tk.Toplevel(self)
        dialog.title("Manual de Utilizare")
        dialog.geometry("700x500")

        frame_text = ttk.Frame(dialog)
        frame_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        scrollbar = ttk.Scrollbar(frame_text)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        text = tk.Text(frame_text, wrap=tk.WORD, yscrollcommand=scrollbar.set)
        text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar.config(command=text.yview)

        manual_content = """
MANUAL DE UTILIZARE - SIMULATOR EPIDEMIOLOGIC v3.0
=================================================

1. INTRODUCERE
--------------
Această aplicație permite simularea răspândirii epidemiilor folosind modele matematice 
consacrate (SIR, SEIR, SIRS) într-un mediu vizual interactiv.

2. MODELE DISPONIBILE
--------------------
• SIR (Susceptibil-Infectat-Recuperat)
  - Model clasic pentru boli cu imunitate permanentă
  - Folosit pentru: rujeolă, oreion, variolă

• SEIR (Susceptibil-Expus-Infectat-Recuperat)
  - Include perioada de incubație
  - Folosit pentru: COVID-19, gripă, SARS

• SIRS (Susceptibil-Infectat-Recuperat-Susceptibil)
  - Imunitate temporară
  - Folosit pentru: răceală comună, gripă sezonieră

3. MODUL DE EDITARE
------------------
În modul de editare puteți:
- Click pe grid pentru a adăuga persoane infectate
- Click dreapta pentru a șterge (face susceptibil)
- Ajustați dimensiunea pensetei pentru zone mai mari
- Folosiți șabloanele pentru distribuții predefinite

4. PARAMETRI EPIDEMIOLOGICI
---------------------------
• Rata de transmitere (β): Probabilitatea transmiterii per contact
  - Valori tipice: 0.1-0.5
  - Mai mare = boală mai contagioasă

• Perioada infecțioasă: Cât timp o persoană poate transmite boala
  - COVID-19: ~10 zile
  - Gripă: ~7 zile
  - Rujeolă: ~8 zile

• Rata mortalității (CFR): Proporția cazurilor fatale
  - COVID-19: ~0.5-2%
  - Gripă: ~0.1%
  - SARS: ~10%

• Perioada de incubație (SEIR): Timp până la simptome
  - COVID-19: ~5 zile
  - Gripă: ~2 zile

• Perioada imunității (SIRS): Durata protecției după recuperare
  - Gripă: ~6-12 luni
  - Răceală: ~3-6 luni

5. INTERPRETAREA REZULTATELOR
-----------------------------
• R₀ (numărul de reproducere de bază):
  - < 1: Epidemia se stinge
  - 1-2: Răspândire lentă
  - > 2: Răspândire rapidă

• Rt (numărul de reproducere efectiv):
  - Valoarea curentă a R₀ în populație

• Rata de atac:
  - Procentul populației afectate

• Curba epidemică:
  - Distribuția cazurilor în timp
  - Peak = momentul cu cele mai multe cazuri

6. SCENARII PREDEFINITE
-----------------------
Aplicația include scenarii pentru:
- Focar urban (densitate mare)
- Răspândire rurală (densitate mică)
- Gripă sezonieră (cu imunitate temporară)

7. EXPORTUL DATELOR
------------------
Puteți exporta:
- Date numerice în format CSV sau Excel
- Grafice în format PNG sau PDF
- Rapoarte complete în format text

8. SFATURI PENTRU UTILIZARE
---------------------------
• Începeți cu un număr mic de infectați
• Ajustați parametrii gradual pentru a vedea efectul
• Comparați scenarii pentru a înțelege dinamica
• Folosiți pauza pentru a analiza momentele cheie

9. LIMITĂRI
-----------
• Modelul presupune populație omogenă
• Nu include structura de vârstă
• Nu modelează intervențiile complexe
• Contactele sunt limitate la vecini direcți

10. APLICAȚII PRACTICE
----------------------
• Educație în epidemiologie
• Planificare răspuns epidemic
• Evaluare impact intervenții
• Comunicare publică despre epidemii

Pentru întrebări suplimentare, contactați echipa de dezvoltare.
        """

        text.insert('1.0', manual_content)
        text.config(state=tk.DISABLED)

        ttk.Button(dialog, text="Închide", command=dialog.destroy).pack(pady=10)

    def afiseaza_despre(self):
        dialog = tk.Toplevel(self)
        dialog.title("Despre Aplicație")
        dialog.geometry("500x400")
        dialog.resizable(False, False)

        frame = ttk.Frame(dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Simulator Epidemiologic", 
                 font=('Arial', 18, 'bold')).pack(pady=10)

        ttk.Label(frame, text="Versiune 3.0", 
                 font=('Arial', 12)).pack()

        canvas = tk.Canvas(frame, width=100, height=100, bg='white')
        canvas.pack(pady=10)

        canvas.create_oval(30, 30, 70, 70, fill='#e74c3c', outline='#c0392b', width=2)
        for angle in range(0, 360, 45):
            import math
            x1 = 50 + 20 * math.cos(math.radians(angle))
            y1 = 50 + 20 * math.sin(math.radians(angle))
            x2 = 50 + 30 * math.cos(math.radians(angle))
            y2 = 50 + 30 * math.sin(math.radians(angle))
            canvas.create_line(x1, y1, x2, y2, fill='#c0392b', width=2)
            canvas.create_oval(x2-3, y2-3, x2+3, y2+3, fill='#e74c3c', outline='#c0392b')

        descriere = """
Aplicație dezvoltată pentru simularea și analiza
răspândirii epidemiilor folosind modele matematice
compartimentale (SIR, SEIR, SIRS).

Destinată pentru:
• Epidemiologi și profesioniști în sănătate publică
• Cercetători în domeniul bolilor infecțioase
• Educație și pregătire academică
• Planificare și răspuns epidemic

Caracteristici principale:
• Editare vizuală intuitivă a condițiilor inițiale
• Simulare în timp real cu vizualizare dinamică
• Analiză statistică avansată
• Export date și rapoarte profesionale
• Scenarii predefinite și personalizabile
        """

        ttk.Label(frame, text=descriere, justify=tk.CENTER).pack(pady=10)

        ttk.Label(frame, text="Dezvoltat în Python cu Tkinter, NumPy și Matplotlib", 
                 font=('Arial', 10, 'italic')).pack(pady=5)

        ttk.Button(frame, text="Închide", command=dialog.destroy).pack(pady=10)

def main():
    app = SimulatorEpidemiologic()

    app.incarca_scenarii_fisier()

    try:
        app.tk.call('source', 'azure.tcl')
        app.tk.call('set_theme', 'light')
    except:
        pass

    app.update_idletasks()
    width = app.winfo_width()
    height = app.winfo_height()
    x = (app.winfo_screenwidth() // 2) - (width // 2)
    y = (app.winfo_screenheight() // 2) - (height // 2)
    app.geometry(f'{width}x{height}+{x}+{y}')

    app.mainloop()

if __name__ == "__main__":
    main()