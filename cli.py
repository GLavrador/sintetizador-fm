import argparse
from fm_core import fm_sopro, fm_corda, fm_bate
from utils_audio import save_wav, try_play

def main():
    p = argparse.ArgumentParser(description="CLI — Sintetizador FM (sopro/corda/bate).")
    p.add_argument("--tipo", choices=["sopro","corda","bate"], default=None, help="Tipo de som / patch.")
    p.add_argument("--freq", type=float, default=220.0, help="Frequência base (Hz).")
    p.add_argument("--dur", "--duracao", dest="dur", type=float, default=None, help="Duração (s).")
    p.add_argument("--fs", type=int, default=48000, help="Frequência de amostragem (Hz).")
    p.add_argument("--play", action="store_true", help="Tocar após gerar (se possível).")
    p.add_argument("--abertura", type=float, default=0.6, help="Abertura da batida (0..1).")
    args = p.parse_args()

    fs = args.fs
    tipo = args.tipo

    if tipo is None:
        # gera pacote de demonstração
        y1 = fm_sopro(220.0, duracao=2.3, f_amostragem=fs)
        y2 = fm_corda(196.0, duracao=3.0, f_amostragem=fs)
        y3 = fm_bate(80.0,  duracao=0.6, f_amostragem=fs, abertura=0.35)

        save_wav("out/sopro_220.wav", y1, fs)
        save_wav("out/corda_196.wav", y2, fs)
        save_wav("out/bate_80_fechado.wav", y3, fs)
        print("Gerado: out/sopro_220.wav, out/corda_196.wav, out/bate_80_fechado.wav")
        return

    # individual
    if tipo == "sopro":
        dur = args.dur if args.dur is not None else 2.0
        y = fm_sopro(args.freq, duracao=dur, f_amostragem=fs)
        out = f"out/sopro_{int(args.freq)}.wav"
    elif tipo == "corda":
        dur = args.dur if args.dur is not None else 3.0
        y = fm_corda(args.freq, duracao=dur, f_amostragem=fs)
        out = f"out/corda_{int(args.freq)}.wav"
    else:
        dur = args.dur if args.dur is not None else 0.5
        y = fm_bate(args.freq, duracao=dur, f_amostragem=fs, abertura=args.abertura)
        out = f"out/bate_{int(args.freq)}_{args.abertura:.2f}.wav"

    save_wav(out, y, fs)
    print(f"Gerado: {out}")
    if args.play:
        ok = try_play(y, fs)
        print("Tocando..." if ok else "Não foi possível tocar (biblioteca 'sounddevice' ausente?).")

if __name__ == "__main__":
    main()
