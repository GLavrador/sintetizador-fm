import numpy as np

def _adsr(t, fs, attack=0.01, decay=0.1, sustain_level=0.7, release=0.1, dur=1.0):
    n = len(t)
    env = np.zeros(n, dtype=np.float64)
    aN = int(attack * fs)
    dN = int(decay * fs)
    rN = int(release * fs)
    sN = max(0, n - (aN + dN + rN))

    idx = 0
    if aN > 0:
        env[idx:idx+aN] = np.linspace(0.0, 1.0, aN, endpoint=False)
        idx += aN
    if dN > 0:
        env[idx:idx+dN] = np.linspace(1.0, sustain_level, dN, endpoint=False)
        idx += dN
    if sN > 0:
        env[idx:idx+sN] = sustain_level
        idx += sN
    if rN > 0:
        env[idx:idx+rN] = np.linspace(env[idx-1] if idx>0 else sustain_level, 0.0, rN, endpoint=True)

    if len(env) != n:
        env = np.resize(env, n)
    return env

def _exp_decay(t, tau):
    return np.exp(-t / max(1e-6, tau))

def fm_synth(f_port, f_mod, env_port, env_mod, duracao, f_amostragem):
    fs = int(f_amostragem)
    t = np.linspace(0, duracao, int(duracao * fs), endpoint=False)

    f_mod_arr = (np.ones_like(t) * f_mod) if np.isscalar(f_mod) else np.asarray(f_mod, dtype=np.float64)
    A = np.asarray(env_port, dtype=np.float64)
    I = np.asarray(env_mod,  dtype=np.float64)
    assert len(A) == len(t) and len(I) == len(t) and len(f_mod_arr) == len(t), "Envelopes/f_mod devem ter o mesmo tamanho de t"

    phase_mod = 2*np.pi * np.cumsum(f_mod_arr) / fs
    y = A * np.sin(2*np.pi*f_port*t + I * np.sin(phase_mod))

    maxv = np.max(np.abs(y)) if np.max(np.abs(y))>0 else 1.0
    return (y / maxv).astype(np.float32)

def fm_sopro(frequencia, duracao=2.0, f_amostragem=48000, brilho=0.6):
    """
    Sopro: ataque/decay suaves; I(t) ~ k * A(t).
    'brilho' (0..1) controla I0 e levemente f_m/f_c: mais brilho => mais sidebands.
    """
    fs = int(f_amostragem)
    t = np.linspace(0, duracao, int(duracao*fs), endpoint=False)

    f_c = float(frequencia)
    # variar levemente f_m ratio com brilho (2.0 .. 2.4)
    f_m_ratio = 2.0 + 0.4*float(np.clip(brilho, 0.0, 1.0))
    f_m = f_m_ratio * f_c

    A = _adsr(t, fs, attack=0.08, decay=0.25, sustain_level=0.8, release=0.2, dur=duracao)
    # I0 base: 1.8 .. 3.2
    I0 = 1.8 + 1.4*float(np.clip(brilho, 0.0, 1.0))
    I = I0 * A

    return fm_synth(f_c, f_m, A, I, duracao, fs)

def fm_corda(frequencia, duracao=3.0, f_amostragem=48000, brilho=0.6):
    """
    Corda: amplitude decai exponencialmente; I(t) decai mais rápido.
    'brilho' (0..1) controla o I0 inicial e um leve ajuste em f_m/f_c.
    """
    fs = int(f_amostragem)
    t = np.linspace(0, duracao, int(duracao*fs), endpoint=False)

    f_c = float(frequencia)
    # ratio 2.2 .. 2.8 (centra perto de 2.5)
    f_m_ratio = 2.2 + 0.6*float(np.clip(brilho, 0.0, 1.0))
    f_m = f_m_ratio * f_c

    tau_A = 0.9 * duracao
    tau_I = 0.35 * duracao

    A = _exp_decay(t, tau_A)
    # I0 base: 2.5 .. 4.0
    I0 = 2.5 + 1.5*float(np.clip(brilho, 0.0, 1.0))
    I = I0 * _exp_decay(t, tau_I)

    A = np.minimum(A, _adsr(t, fs, attack=0.005, decay=0.0, sustain_level=1.0, release=0.0, dur=duracao))
    return fm_synth(f_c, f_m, A, I, duracao, fs)

def fm_bate(frequencia, duracao=0.5, f_amostragem=48000, abertura=0.5):
    """
    Batida inarmônica. 'abertura' (0..1) = quão aberto/brilhante.
    """
    fs = int(f_amostragem)
    t = np.linspace(0, duracao, int(duracao*fs), endpoint=False)

    f_c0 = float(frequencia)
    sweep = np.exp(-t / max(1e-3, 0.12*duracao))
    f_c_t = f_c0 * (0.85 + 0.15 * sweep)

    f_m_ratio = 1.7 + 2.3*float(np.clip(abertura, 0.0, 1.0))
    f_m = f_m_ratio * f_c0

    A = _exp_decay(t, tau=0.08*duracao)
    I0 = 8.0 * (0.6 + 0.8*abertura)
    I = I0 * _exp_decay(t, tau=0.05*duracao)

    A = np.minimum(A, _adsr(t, fs, attack=0.002, decay=0.0, sustain_level=1.0, release=0.0, dur=duracao))

    phase_mod = 2*np.pi * np.cumsum(np.ones_like(t)*f_m) / fs
    phase_car = 2*np.pi * np.cumsum(f_c_t) / fs
    y = A * np.sin(phase_car + I * np.sin(phase_mod))
    maxv = np.max(np.abs(y)) if np.max(np.abs(y))>0 else 1.0
    return (y / maxv).astype(np.float32)
