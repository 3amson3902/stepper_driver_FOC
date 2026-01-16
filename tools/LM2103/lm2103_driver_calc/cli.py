from __future__ import annotations

import argparse
import math
from dataclasses import asdict

from .equation import (
    GateDriveParams,
    calculate_max_bootstrap_cap_drop,
    estimate_bootstrap_capacitance_min,
    estimate_dynamic_gate_losses,
    estimate_gate_resistor,
    estimate_gvdd_capacitance_min,
    estimate_level_shifter_dynamic_losses,
    estimate_level_shifter_losses,
    estimate_max_allowable_power_dissipation,
    estimate_static_power_losses,
    estimate_total_driver_power_loss,
    peak_gh_pulldown_current,
    peak_gh_pullup_current,
    peak_gl_pulldown_current,
    peak_gl_pullup_current,
    total_charge_per_cycle,
)


def _fmt_si(value: float, unit: str) -> str:
    if value is None or (isinstance(value, float) and (math.isnan(value) or math.isinf(value))):
        return f"n/a {unit}".strip()

    prefixes = [
        (1e-12, "p"),
        (1e-9, "n"),
        (1e-6, "u"),
        (1e-3, "m"),
        (1.0, ""),
        (1e3, "k"),
        (1e6, "M"),
    ]

    abs_v = abs(value)
    chosen = (1.0, "")
    for scale, prefix in prefixes:
        if abs_v >= scale:
            chosen = (scale, prefix)

    scale, prefix = chosen
    return f"{value / scale:.4g} {prefix}{unit}".strip()


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="LM2103 driver calculator")

    # Primary params (from GateDriveParams)
    p.add_argument("--v-gvdd", type=float, default=12.0, help="Gate drive supply VGVDD [V]")
    p.add_argument("--v-dh", type=float, default=1.0, help="Bootstrap diode Vf (VDH) [V]")
    p.add_argument("--v-bstl", type=float, default=7.75, help="UVLO threshold (VBSTL) [V]")
    p.add_argument("--qg-nc", type=float, default=17.0, help="Total MOSFET gate charge Qg [nC]")
    p.add_argument("--i-bsts-ua", type=float, default=33.3, help="High-side leakage IBSTS [uA]")
    p.add_argument("--i-bst-ua", type=float, default=150.0, help="Bootstrap leakage IBST [uA]")
    p.add_argument("--d-max", type=float, default=0.95, help="Max duty cycle D (0..1)")
    p.add_argument("--fsw-khz", type=float, default=50.0, help="Switching frequency fSW [kHz]")
    p.add_argument("--r-theta-ja", type=float, default=133.2, help="Thermal resistance RθJA [°C/W]")

    # Gate current / losses inputs
    p.add_argument("--rghh", type=float, default=2.0, help="Internal GH pull-up resistance RGHH [ohm]")
    p.add_argument("--rghl", type=float, default=1.5, help="Internal GH pull-down resistance RGHL [ohm]")
    p.add_argument("--rglh", type=float, default=1.0, help="Internal GL pull-up resistance RGLH [ohm]")
    p.add_argument("--rgll", type=float, default=0.8, help="Internal GL pull-down resistance RGLL [ohm]")
    p.add_argument("--r-gate", type=float, default=2.2, help="External gate resistor RGATE [ohm]")
    p.add_argument("--r-gfet-int", type=float, default=1.0, help="MOSFET internal gate resistance RGFET_INT [ohm]")

    p.add_argument("--i-gvdd-ma", type=float, default=2.5, help="Quiescent current from GVDD IGVDD [mA]")
    p.add_argument("--v-f", type=float, default=0.7, help="Bootstrap diode forward voltage VF [V]")

    p.add_argument("--v-bst", type=float, default=12.0, help="Bootstrap voltage VBST [V] (for losses calcs)")
    p.add_argument("--duty", type=float, default=0.5, help="Duty cycle D (0..1) for loss calcs")

    p.add_argument("--q-p-nc", type=float, default=5.0, help="Parasitic level-shifter charge QP [nC]")

    p.add_argument("--t-j", type=float, default=150.0, help="Max junction temperature TJ [°C]")
    p.add_argument("--t-a", type=float, default=50.0, help="Ambient temperature TA [°C]")

    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    params = GateDriveParams(
        v_gvdd=args.v_gvdd,
        v_dh=args.v_dh,
        v_bstl=args.v_bstl,
        q_g_total=args.qg_nc * 1e-9,
        i_bsts=args.i_bsts_ua * 1e-6,
        i_bst=args.i_bst_ua * 1e-6,
        d_max=args.d_max,
        freq_swi_target=args.fsw_khz * 1e3,
        r_theta_ja=args.r_theta_ja,
    )

    # Capacitors
    delta_v_bst = calculate_max_bootstrap_cap_drop(params, params.v_bstl)
    q_total = total_charge_per_cycle(params)
    c_bst_min = estimate_bootstrap_capacitance_min(params, params.v_bstl)
    c_gvdd_min = estimate_gvdd_capacitance_min(params, params.v_bstl)

    # Gate resistors / currents
    r_gate_recommended = estimate_gate_resistor(params)
    i_ghh = peak_gh_pullup_current(params, args.rghh, args.r_gate, args.r_gfet_int)
    i_ghl = peak_gh_pulldown_current(params, args.rghl, args.r_gate, args.r_gfet_int)
    i_glh = peak_gl_pullup_current(params, args.rglh, args.r_gate, args.r_gfet_int)
    i_gll = peak_gl_pulldown_current(params, args.rgll, args.r_gate, args.r_gfet_int)

    # Losses
    p_qc = estimate_static_power_losses(
        params,
        i_gvdd=args.i_gvdd_ma * 1e-3,
        i_bst=params.i_bst,
        v_f=args.v_f,
    )

    p_ibsts = estimate_level_shifter_losses(args.v_bst, params.i_bsts, args.duty)

    r_gd_avg = (args.rghh + args.rghl) / 2.0
    p_qg = estimate_dynamic_gate_losses(
        params,
        q_g=params.q_g_total,
        r_gd_avg=r_gd_avg,
        r_gate=args.r_gate,
        r_gfet_int=args.r_gfet_int,
    )

    p_ls = estimate_level_shifter_dynamic_losses(args.v_bst, args.q_p_nc * 1e-9, params.freq_swi_target)

    p_total = estimate_total_driver_power_loss(p_qc, p_ibsts, p_qg, p_ls)

    p_max = estimate_max_allowable_power_dissipation(args.t_j, args.t_a, params.r_theta_ja)

    print("LM2103 Driver Calculator")
    print("=" * 28)
    print("\nInputs (normalized):")
    for k, v in asdict(params).items():
        print(f"- {k}: {v}")

    print("\nBootstrap capacitors:")
    print(f"- ΔVBST max: {_fmt_si(delta_v_bst, 'V')}")
    print(f"- Q_total/cycle: {_fmt_si(q_total, 'C')}")
    print(f"- Cboot(min): {_fmt_si(c_bst_min, 'F')}")
    print(f"- Cgvdd(min): {_fmt_si(c_gvdd_min, 'F')}")

    print("\nGate resistor & peak currents:")
    print(f"- Rgate(recommended): {r_gate_recommended:.3g} ohm")
    print(f"- IGHH peak: {_fmt_si(i_ghh, 'A')}")
    print(f"- IGHL peak: {_fmt_si(i_ghl, 'A')}")
    print(f"- IGLH peak: {_fmt_si(i_glh, 'A')}")
    print(f"- IGLL peak: {_fmt_si(i_gll, 'A')}")

    print("\nDriver IC losses:")
    print(f"- P_QC (static): {_fmt_si(p_qc, 'W')}")
    print(f"- P_IBSTS: {_fmt_si(p_ibsts, 'W')}")
    print(f"- P_QG: {_fmt_si(p_qg, 'W')}")
    print(f"- P_LS: {_fmt_si(p_ls, 'W')}")
    print(f"- P_total: {_fmt_si(p_total, 'W')}")

    print("\nThermal check:")
    print(f"- P_max (TJ={args.t_j}°C, TA={args.t_a}°C): {_fmt_si(p_max, 'W')}")
    print(f"- Margin (P_max - P_total): {_fmt_si(p_max - p_total, 'W')}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
