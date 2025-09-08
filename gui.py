import tkinter as tk
from tkinter import ttk, messagebox
from fm_core import fm_sopro, fm_corda, fm_bate
from utils_audio import save_wav, try_play

FS = 48000

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sintetizador FM")
        self.geometry("440x370")

        self.tipo = tk.StringVar(value="sopro")
        self.freq = tk.DoubleVar(value=220.0)
        self.dur  = tk.DoubleVar(value=2.0)
        # "Brilho" para sopro/corda
        # "Abertura" para bate
        self.abertura_brilho = tk.DoubleVar(value=0.6)

        frm = ttk.Frame(self, padding=12)
        frm.pack(fill="both", expand=True)

        ttk.Label(frm, text="Tipo").grid(row=0, column=0, sticky="w")
        ttk.OptionMenu(frm, self.tipo, "sopro", "sopro","corda","bate", command=self._on_tipo).grid(row=0, column=1, sticky="ew")

        ttk.Label(frm, text="Frequência (Hz)").grid(row=1, column=0, sticky="w")
        tk.Scale(frm, variable=self.freq, from_=30, to=1000, orient="horizontal", resolution=1).grid(row=1, column=1, sticky="ew")

        ttk.Label(frm, text="Duração (s)").grid(row=2, column=0, sticky="w")
        tk.Scale(frm, variable=self.dur, from_=0.1, to=5.0, orient="horizontal", resolution=0.1).grid(row=2, column=1, sticky="ew")

        self.lbl_ab = ttk.Label(frm, text="Brilho (0..1)")
        self.lbl_ab.grid(row=3, column=0, sticky="w")
        self.scale_ab = tk.Scale(frm, variable=self.abertura_brilho, from_=0.0, to=1.0, orient="horizontal", resolution=0.01)
        self.scale_ab.grid(row=3, column=1, sticky="ew")

        btns = ttk.Frame(frm)
        btns.grid(row=4, column=0, columnspan=2, pady=12)
        ttk.Button(btns, text="Gerar WAV", command=self.gerar).pack(side="left", padx=6)
        ttk.Button(btns, text="Tocar", command=self.tocar).pack(side="left", padx=6)

        for i in range(2):
            frm.columnconfigure(i, weight=1)

        self._on_tipo(self.tipo.get())

    def _on_tipo(self, val):
        # ajusta rótulo e defaults de duração
        if val == "corda":
            self.dur.set(3.0)
            self.lbl_ab.configure(text="Brilho (0..1)")
        elif val == "sopro":
            self.dur.set(2.0)
            self.lbl_ab.configure(text="Brilho (0..1)")
        elif val == "bate":
            self.dur.set(0.5)
            self.lbl_ab.configure(text="Abertura (0..1)")

    def _render(self):
        tipo = self.tipo.get()
        f = float(self.freq.get())
        d = float(self.dur.get())
        ab = float(self.abertura_brilho.get())
        if tipo == "sopro":
            return fm_sopro(f, d, FS, brilho=ab)
        elif tipo == "corda":
            return fm_corda(f, d, FS, brilho=ab)
        else:
            return fm_bate(f, d, FS, abertura=ab)

    def gerar(self):
        y = self._render()
        nome = f"out/{self.tipo.get()}_{int(self.freq.get())}.wav"
        save_wav(nome, y, FS)
        messagebox.showinfo("OK", f"Arquivo gerado: {nome}")

    def tocar(self):
        y = self._render()
        ok = try_play(y, FS)
        if not ok:
            messagebox.showwarning("Aviso", "Não foi possível tocar. Instale 'sounddevice' ou abra o WAV gerado.")

if __name__ == "__main__":
    App().mainloop()
