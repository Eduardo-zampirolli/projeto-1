#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TP1 TSI - Centrale Lille G1 : Introduction au filtrage numérique
Binôme : ZAMPIROLLI & TAN

Script autonome regroupant l'ensemble des codes et vérifications numériques du TP1 :
- Tracé des gabarits (passe-bande et passe-bas)
- Question 5 : Synthèse du filtre RIF de Kaiser, réponse impulsionnelle et DSP (entrée / sortie)
- Question 6 : Recherche des ordres minimums et comparaison des filtres RIF (firwin, firls, remez)
- Question 7 : Ordres et comparaison des filtres RII (ellip, butter, cheby1, cheby2)

Utilise `scipy.signal` s'il est installé, ou des implémentations numériques équivalentes en NumPy pur.
"""

import argparse
import os
import sys

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.gridspec import GridSpec

try:
    import scipy.signal as sg

    HAS_SCIPY = True
except ImportError:
    sg = None
    HAS_SCIPY = False


# =============================================================================
# Implémentations de secours (NumPy pur) lorsque SciPy n'est pas installé
# =============================================================================


def _freqz_fir(b: np.ndarray, nsamples: int, fs: float):
    w = np.linspace(0.0, np.pi, nsamples, endpoint=False)
    k = np.arange(len(b))
    h = np.exp(-1j * np.outer(w, k)) @ b
    freq_hz = (w / (2.0 * np.pi)) * fs
    return freq_hz, h


def _periodogram_boxcar(x: np.ndarray, fs: float):
    s = x - np.mean(x)
    n = len(s)
    spec = np.fft.rfft(s)
    pxx = (np.abs(spec) ** 2) / (fs * n)
    if n % 2 == 0:
        pxx[1:-1] *= 2.0
    else:
        pxx[1:] *= 2.0
    freqs = np.fft.rfftfreq(n, d=1.0 / fs)
    return freqs, pxx


def _kaiserord_np(ripple_db: float, width_norm: float):
    a = abs(ripple_db)
    if a > 50.0:
        beta = 0.1102 * (a - 8.7)
    elif a > 21.0:
        beta = 0.5842 * (a - 21.0) ** 0.4 + 0.07886 * (a - 21.0)
    else:
        beta = 0.0
    numtaps = int(np.ceil((a - 7.95) / 2.285 / (np.pi * width_norm) + 1.0))
    return numtaps, beta


def _firwin_kaiser_np(numtaps: int, cutoff_hz: float, beta: float, fs: float, scale: bool = False):
    cutoff_norm = cutoff_hz / (0.5 * fs)
    alpha = 0.5 * (numtaps - 1)
    m = np.arange(numtaps) - alpha
    n_idx = np.arange(numtaps)
    w = np.i0(beta * np.sqrt(np.maximum(0.0, 1.0 - (2.0 * n_idx / (numtaps - 1) - 1.0) ** 2))) / np.i0(beta)
    h = cutoff_norm * np.sinc(cutoff_norm * m) * w
    if scale:
        h /= np.sum(h)
    return h


def _firwin_hamming_np(numtaps: int, cutoff_hz: float, fs: float):
    cutoff_norm = cutoff_hz / (0.5 * fs)
    alpha = 0.5 * (numtaps - 1)
    m = np.arange(numtaps) - alpha
    n_idx = np.arange(numtaps)
    w = 0.54 - 0.46 * np.cos(2.0 * np.pi * n_idx / (numtaps - 1))
    h = cutoff_norm * np.sinc(cutoff_norm * m) * w
    h /= np.sum(h)
    return h


def _firls_np(numtaps: int, bands_hz: np.ndarray, desired_amp: np.ndarray, fs: float):
    m_half = (numtaps - 1) // 2
    bands = np.asarray(bands_hz, dtype=float) / (0.5 * fs)
    desired = np.asarray(desired_amp, dtype=float)
    k = np.arange(m_half + 1)
    q_mat = np.zeros((m_half + 1, m_half + 1))
    b_vec = np.zeros(m_half + 1)

    for i in range(0, len(bands), 2):
        f0, f1 = bands[i], bands[i + 1]
        d0 = desired[i]

        def int_cos(n_arr):
            res = np.zeros_like(n_arr, dtype=float)
            z = n_arr == 0
            res[z] = f1 - f0
            nz = ~z
            res[nz] = (np.sin(np.pi * n_arr[nz] * f1) - np.sin(np.pi * n_arr[nz] * f0)) / (np.pi * n_arr[nz])
            return res

        q_mat += 0.5 * (int_cos(k[:, None] - k[None, :]) + int_cos(k[:, None] + k[None, :]))
        b_vec += d0 * int_cos(k)

    a = np.linalg.solve(q_mat, b_vec)
    h = np.zeros(numtaps)
    h[m_half] = a[0]
    for idx in range(1, m_half + 1):
        h[m_half - idx] = 0.5 * a[idx]
        h[m_half + idx] = 0.5 * a[idx]
    return h


def _remez_np(numtaps: int, bands_hz: np.ndarray, desired_bands: np.ndarray, fs: float, maxiter: int = 50):
    m_half = (numtaps - 1) // 2
    r = m_half + 2
    n_grid = 64 * numtaps
    f_pb = np.linspace(
        bands_hz[0] / fs,
        bands_hz[1] / fs,
        max(200, int(n_grid * (bands_hz[1] - bands_hz[0]) / (0.5 * fs))),
    )
    f_sb = np.linspace(
        bands_hz[2] / fs,
        bands_hz[3] / fs,
        max(200, int(n_grid * (bands_hz[3] - bands_hz[2]) / (0.5 * fs))),
    )
    f_grid = np.concatenate([f_pb, f_sb])
    d_grid = np.concatenate([np.full_like(f_pb, desired_bands[0]), np.full_like(f_sb, desired_bands[1])])
    ext_idx = np.round(np.linspace(0, len(f_grid) - 1, r)).astype(int)
    k = np.arange(m_half + 1)

    for _ in range(maxiter):
        f_ext = f_grid[ext_idx]
        d_ext = d_grid[ext_idx]
        c_mat = np.cos(2.0 * np.pi * np.outer(f_ext, k))
        signs = ((-1.0) ** np.arange(r))[:, None]
        sol = np.linalg.solve(np.hstack([c_mat, signs]), d_ext)
        a = sol[: m_half + 1]

        err = np.cos(2.0 * np.pi * np.outer(f_grid, k)) @ a - d_grid
        pb_end = len(f_pb) - 1
        sb_start = len(f_pb)
        cand = []
        for i in range(len(err)):
            if i in (0, pb_end, sb_start, len(err) - 1):
                cand.append(i)
            elif (err[i] >= err[i - 1] and err[i] >= err[i + 1] and err[i] > 0) or (
                err[i] <= err[i - 1] and err[i] <= err[i + 1] and err[i] < 0
            ):
                cand.append(i)

        alt = []
        for idx in cand:
            if not alt:
                alt.append(idx)
            elif np.sign(err[idx]) == np.sign(err[alt[-1]]):
                if abs(err[idx]) > abs(err[alt[-1]]):
                    alt[-1] = idx
            else:
                alt.append(idx)

        while len(alt) > r:
            if abs(err[alt[0]]) < abs(err[alt[-1]]):
                alt.pop(0)
            else:
                alt.pop()

        if len(alt) == r and np.array_equal(ext_idx, np.array(alt)):
            break
        if len(alt) == r:
            ext_idx = np.array(alt)
        else:
            break

    h = np.zeros(numtaps)
    h[m_half] = a[0]
    for idx in range(1, m_half + 1):
        h[m_half - idx] = 0.5 * a[idx]
        h[m_half + idx] = 0.5 * a[idx]
    return h


def _ellipk_np(m: float) -> float:
    a, b = 1.0, np.sqrt(1.0 - m)
    for _ in range(30):
        a, b = 0.5 * (a + b), np.sqrt(a * b)
    return float(np.pi / (2.0 * a))


def _iir_order_np(ftype: str, wp: float, ws: float, gpass_db: float, gstop_db: float, fs: float) -> int:
    wp_norm = wp / (0.5 * fs)
    ws_norm = ws / (0.5 * fs)
    nat = np.tan(np.pi * ws_norm / 2.0) / np.tan(np.pi * wp_norm / 2.0)
    gp = 10.0 ** (0.1 * gpass_db)
    gs = 10.0 ** (0.1 * gstop_db)
    if ftype == "butter":
        return int(np.ceil(np.log10((gs - 1.0) / (gp - 1.0)) / (2.0 * np.log10(nat))))
    if ftype in ("cheby1", "cheby2"):
        return int(np.ceil(np.arccosh(np.sqrt((gs - 1.0) / (gp - 1.0))) / np.arccosh(nat)))
    if ftype == "ellip":
        k = 1.0 / nat
        k1 = np.sqrt((gp - 1.0) / (gs - 1.0))
        return int(np.ceil((_ellipk_np(k**2) * _ellipk_np(1.0 - k1**2)) / (_ellipk_np(1.0 - k**2) * _ellipk_np(k1**2))))
    raise ValueError(f"Type RII inconnu : {ftype}")


# =============================================================================
# Fonctions correspondant aux différentes parties du TP1
# =============================================================================


def plot_templates(show: bool = True):
    """Introduction & Exercice : tracé des gabarits passe-bande et passe-bas."""
    fe = 512
    gstop, gpass, gpass_min = 40, 3, 0

    # Gabarit passe-bande (Introduction)
    wp_bp = np.array([0.2, 0.4]) * fe
    ws_bp = np.array([0.15, 0.45]) * fe
    fig1, ax1 = plt.subplots()
    ax1.set_title("Gabarit d'un filtre passe-bande")
    ax1.hlines([-gstop, gpass, -gstop, gpass_min], [0.0, wp_bp[0], ws_bp[1], wp_bp[0]], [ws_bp[0], wp_bp[1], 0.5 * fe, wp_bp[1]], colors="r", linestyle="dashed")
    ax1.set_ylabel("Amplitude [dB]")
    ax1.set_xlabel(r"Fréquence $\nu$ [Hz]")
    ax1.grid(True)
    ax1.set_ylim([-50, 10])
    ax1.set_xlim([0.0, fe / 2])
    ax1.yaxis.set_major_locator(matplotlib.ticker.LinearLocator(7))

    # Gabarit passe-bas (Exercice)
    wp_lp = 0.20 * fe
    ws_lp = 0.25 * fe
    fig2, ax2 = plt.subplots()
    ax2.set_title("Gabarit filtre passe-bas")
    ax2.hlines([gpass, -gstop, gpass_min], [0.0, ws_lp, 0.0], [wp_lp, 0.5 * fe, wp_lp], colors="r", linestyle="dashed")
    ax2.set_ylabel("Amplitude [dB]")
    ax2.set_xlabel("Fréquence [Hz]")
    ax2.grid(True)
    ax2.set_ylim([-50, 10])
    ax2.set_xlim([0.0, fe / 2])
    ax2.yaxis.set_major_locator(matplotlib.ticker.LinearLocator(7))

    if show:
        plt.show()
    else:
        plt.close(fig1)
        plt.close(fig2)


def run_question5(show: bool = True):
    """Question 5 : synthèse RIF de Kaiser, réponse impulsionnelle et DSP entrée/sortie."""
    fe = 512.0
    t_dur = 1.0
    n_ech = int(np.ceil(t_dur * fe))
    f0, f1 = 32.0, 200.0
    t = np.arange(0, n_ech) / fe
    x = 10.0 * (np.sin(2 * np.pi * f0 * t) + np.sin(2 * np.pi * f1 * t))

    gstop, gpass = 40.0, 3.0
    wp, ws = 0.20 * fe, 0.25 * fe
    width = abs(ws - wp)

    if HAS_SCIPY:
        numtaps, beta = sg.kaiserord(gstop, width / (0.5 * fe))
        b = sg.firwin(numtaps, ws, window=("kaiser", beta), scale=False, fs=fe)
        y = sg.lfilter(b, 1, x)
        f, gamma_x = sg.periodogram(x, fs=fe, window="boxcar", detrend="constant", return_onesided=True, scaling="density")
        _, gamma_y = sg.periodogram(y, fs=fe, window="boxcar", detrend="constant", return_onesided=True, scaling="density")
    else:
        numtaps, beta = _kaiserord_np(gstop, width / (0.5 * fe))
        b = _firwin_kaiser_np(numtaps, ws, beta, fs=fe, scale=False)
        y = np.convolve(x, b)[:n_ech]
        f, gamma_x = _periodogram_boxcar(x, fs=fe)
        _, gamma_y = _periodogram_boxcar(y, fs=fe)

    idx_f0 = int(np.argmin(np.abs(f - f0)))
    idx_f1 = int(np.argmin(np.abs(f - f1)))
    print("=== Question 5 : Filtre RIF passe-bas de Kaiser ===")
    print(f"  Nombre de coefficients I = {numtaps} (ordre {numtaps - 1}), beta = {beta:.4f}")
    print(f"  DSP à f0 = 32 Hz  : Gamma_x = {10 * np.log10(gamma_x[idx_f0]):6.2f} dB -> Gamma_y = {10 * np.log10(gamma_y[idx_f0]):6.2f} dB")
    print(f"  DSP à f1 = 200 Hz : Gamma_x = {10 * np.log10(gamma_x[idx_f1]):6.2f} dB -> Gamma_y = {10 * np.log10(gamma_y[idx_f1]):6.2f} dB")

    fig1 = plt.figure()
    plt.plot(np.arange(0, b.size) / fe, b)
    plt.xlabel(r"Temps $t$ [s]")
    plt.ylabel(r"$h(t)$")
    plt.title("Réponse impulsionnelle filtre RIF (Kaiser)")
    plt.grid(True)

    fig2 = plt.figure(figsize=(10, 6), layout="constrained")
    gs = GridSpec(1, 2, figure=fig2)
    ax1 = fig2.add_subplot(gs[0, 0])
    ax2 = fig2.add_subplot(gs[0, 1])

    ax1.hlines([gpass, -gstop], [0.0, ws], [wp, fe / 2], colors="r", linestyle="dashed")
    ax1.plot(f, 10 * np.log10(np.maximum(np.abs(gamma_x), 1e-12)))
    ax1.set_ylabel(r"$\Gamma_x(\nu)$ [dB]")
    ax1.set_xlabel(r"Fréquence $\nu$ [Hz]")
    ax1.grid(True)
    ax1.set_ylim(-45, 5)
    ax1.set_xlim([0.0, fe / 2])

    ax2.hlines([gpass, -gstop], [0.0, ws], [wp, fe / 2], colors="r", linestyle="dashed")
    ax2.plot(f, 10 * np.log10(np.maximum(np.abs(gamma_y), 1e-12)))
    ax2.set_ylabel(r"$\Gamma_y(\nu)$ [dB]")
    ax2.set_xlabel(r"Fréquence $\nu$ [Hz]")
    ax2.grid(True)
    ax2.set_ylim(-45, 5)
    ax2.set_xlim([0.0, fe / 2])

    if show:
        plt.show()
    else:
        plt.close(fig1)
        plt.close(fig2)


def _design_rif(ftype: str, numtaps: int, fe: float, wp: float, ws: float, gpass: float, gstop: float):
    wn = np.array([0.0, wp, ws, 0.5 * fe])
    amp_tpl = np.array([gpass + 1, gpass + 1, -gstop - 1, -gstop - 1])
    cutoff = (wp + ws) / 2.0

    if HAS_SCIPY:
        if ftype == "firwin":
            return sg.firwin(numtaps, cutoff, window="hamming", fs=fe, pass_zero=True)
        if ftype == "firls":
            return sg.firls(numtaps, wn, 10 ** (amp_tpl / 20.0), weight=None, fs=fe)
        if ftype == "remez":
            return sg.remez(numtaps, wn, 10 ** (amp_tpl[1:-1] / 20.0), weight=None, type="bandpass", maxiter=25, fs=fe)
    else:
        if ftype == "firwin":
            return _firwin_hamming_np(numtaps, cutoff, fs=fe)
        if ftype == "firls":
            return _firls_np(numtaps, wn, 10 ** (amp_tpl / 20.0), fs=fe)
        if ftype == "remez":
            return _remez_np(numtaps, wn, 10 ** (amp_tpl[1:-1] / 20.0), fs=fe)
    raise ValueError(f"Type RIF inconnu : {ftype}")


def run_question6(show: bool = True):
    """Question 6 : détermination des ordres minimums et comparaison des filtres RIF."""
    fe = 512.0
    n_ech = 512
    gstop, gpass = 40.0, 3.0
    wp, ws = 0.20 * fe, 0.25 * fe

    print("\n=== Question 6 : Ordres minimums des filtres RIF (bande coupée <= -40 dB) ===")
    min_configs = {}
    for ftype in ("firwin", "remez", "firls"):
        for numtaps in range(11, 152, 2):
            b = _design_rif(ftype, numtaps, fe, wp, ws, gpass, gstop)
            if HAS_SCIPY:
                w, h = sg.freqz(b, a=1, worN=n_ech, fs=2 * np.pi * fe)
                freq_norm = w / (2 * np.pi) / fe
            else:
                freq_hz, h = _freqz_fir(b, n_ech, fe)
                freq_norm = freq_hz / fe
            amp = 20 * np.log10(np.maximum(np.abs(h), 1e-8))
            pb = amp[freq_norm <= wp / fe]
            sb = amp[freq_norm >= ws / fe]
            if sb.max() <= -gstop:
                min_configs[ftype] = (numtaps, freq_norm, amp, np.unwrap(np.angle(h)))
                print(
                    f"  {ftype:6s} : I_min = {numtaps:3d} (ordre {numtaps - 1:3d}) | "
                    f"BP = [{pb.min():5.2f}, {pb.max():5.2f}] dB | BC_max = {sb.max():6.2f} dB"
                )
                break

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 7), layout="constrained")
    ax1.hlines([gpass, -gstop], [0.0, ws / fe], [wp / fe, 0.5], colors="r", linestyle="dashed", label="Gabarit")
    for ftype, (numtaps, freq_norm, amp, angles) in min_configs.items():
        ax1.plot(freq_norm, amp, label=f"{ftype} (I={numtaps}, ordre={numtaps - 1})")
        ax2.plot(freq_norm, angles, label=f"{ftype} (I={numtaps})")
    ax1.set_title("Comparaison des filtres RIF à leur ordre minimal respectant le gabarit")
    ax1.set_xlim(0.0, 0.5)
    ax1.set_ylim(-80, 10)
    ax1.set_ylabel("Amplitude [dB]")
    ax1.set_xlabel(r"Fréquence normalisée ($\nu/F_e$)")
    ax1.grid(True)
    ax1.legend()

    ax2.set_xlim(0.0, 0.5)
    ax2.set_ylabel("Phase [rad]")
    ax2.set_xlabel(r"Fréquence normalisée ($\nu/F_e$)")
    ax2.grid(True)
    ax2.legend()

    if show:
        plt.show()
    else:
        plt.close(fig)


def run_question7(show: bool = True):
    """Question 7 : synthèse et comparaison des filtres RII (ellip, butter, cheby1, cheby2)."""
    fe = 512.0
    n_ech = 512
    gstop, gpass = 40.0, 3.0
    wp, ws = 0.20 * fe, 0.25 * fe

    print("\n=== Question 7 : Ordres et nombre de coefficients des filtres RII ===")
    if HAS_SCIPY:
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 7), layout="constrained")
        ax1.hlines([gpass, -gstop], [0.0, ws / fe], [wp / fe, 0.5], colors="r", linestyle="dashed", label="Gabarit")
        for ftype in ("ellip", "cheby1", "cheby2", "butter"):
            sos = sg.iirdesign(wp, ws, gpass + 1, gstop, analog=False, ftype=ftype, output="sos", fs=fe)
            b, a = sg.sos2tf(sos)
            w, h = sg.sosfreqz(sos, worN=n_ech, fs=2 * np.pi * fe)
            freq_norm = w / (2 * np.pi) / fe
            amp = 20 * np.log10(np.maximum(np.abs(h), 1e-8))
            angles = np.unwrap(np.angle(h))
            print(f"  {ftype:6s} : I = {b.size:2d}, J = {a.size:2d} (I + J = {b.size + a.size:2d})")
            ax1.plot(freq_norm, amp, label=f"{ftype} (I={b.size}, J={a.size})")
            ax2.plot(freq_norm, angles, label=f"{ftype}")
        ax1.set_title("Comparaison des filtres RII respectant le gabarit")
        ax1.set_xlim(0.0, 0.5)
        ax1.set_ylim(-80, 10)
        ax1.set_ylabel("Amplitude [dB]")
        ax1.set_xlabel(r"Fréquence normalisée ($\nu/F_e$)")
        ax1.grid(True)
        ax1.legend()
        ax2.set_xlim(0.0, 0.5)
        ax2.set_ylabel("Phase [rad]")
        ax2.set_xlabel(r"Fréquence normalisée ($\nu/F_e$)")
        ax2.grid(True)
        ax2.legend()
        if show:
            plt.show()
        else:
            plt.close(fig)
    else:
        for ftype in ("ellip", "cheby1", "cheby2", "butter"):
            order = _iir_order_np(ftype, wp, ws, gpass + 1.0, gstop, fe)
            n_sec = (order + 1) // 2
            sos2tf_len = 2 * n_sec + 1
            print(
                f"  {ftype:6s} : ordre = {order:2d} | I_eff = {order + 1:2d}, J_eff = {order + 1:2d} "
                f"(I+J = {2 * (order + 1):2d} ; sos2tf affiche I=J={sos2tf_len})"
            )


def main():
    parser = argparse.ArgumentParser(description="Exécution des illustrations et vérifications du TP1 TSI.")
    parser.add_argument("--no-show", action="store_true", help="Exécute les calculs sans ouvrir de fenêtres graphiques.")
    args = parser.parse_args()

    if args.no_show:
        matplotlib.use("Agg")

    print(f"Mode de calcul : {'SciPy' if HAS_SCIPY else 'NumPy pur (fallback sans SciPy)'}\n")
    plot_templates(show=not args.no_show)
    run_question5(show=not args.no_show)
    run_question6(show=not args.no_show)
    run_question7(show=not args.no_show)


if __name__ == "__main__":
    main()
