from __future__ import annotations

import math

import streamlit as st

from lm2103_driver_calc.equation import (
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


def _fmt(value: float, unit: str) -> str:
    if value is None or math.isnan(value) or math.isinf(value):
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
    scale, prefix = 1.0, ""
    for s, p in prefixes:
        if abs_v >= s:
            scale, prefix = s, p

    return f"{value / scale:.4g} {prefix}{unit}".strip()


def main() -> None:
    st.set_page_config(page_title="LM2103 Driver Calc", layout="wide")

    st.title("LM2103 Gate Driver Calculator")
    st.caption("Bootstrap caps, peak currents, driver losses, thermal margin")

    with st.sidebar:
        st.subheader("Core inputs")
        v_gvdd = st.number_input("VGVDD [V]", value=12.0, min_value=0.0, step=0.1)
        v_dh = st.number_input("VDH (bootstrap diode Vf) [V]", value=0.7, min_value=0.0, step=0.05)
        v_bstl = st.number_input("VBSTL (UVLO threshold) [V]", value=7.15, min_value=0.0, step=0.05)
        qg_nc = st.number_input("Qg total [nC]", value=17.0, min_value=0.0, step=1.0)
        fsw_khz = st.number_input("fSW [kHz]", value=50.0, min_value=0.1, step=1.0)

        st.subheader("Leakage / duty")
        i_bsts_ua = st.number_input("IBSTS [uA]", value=33.3, min_value=0.0, step=1.0)
        i_bst_ua = st.number_input("IBST [uA]", value=150.0, min_value=0.0, step=1.0)
        d_max = st.slider("Dmax", min_value=0.0, max_value=0.999, value=0.95, step=0.01)

        st.subheader("Resistances")
        r_gate_ext = st.number_input("RGATE (external) [Ω]", value=2.2, min_value=0.0, step=0.1)
        r_gfet_int = st.number_input("RGFET_INT [Ω]", value=1.0, min_value=0.0, step=0.1)
        rghh = st.number_input("RGHH [Ω]", value=2.0, min_value=0.0, step=0.1)
        rghl = st.number_input("RGHL [Ω]", value=1.5, min_value=0.0, step=0.1)
        rglh = st.number_input("RGLH [Ω]", value=1.0, min_value=0.0, step=0.1)
        rgll = st.number_input("RGLL [Ω]", value=0.8, min_value=0.0, step=0.1)

        st.subheader("Loss/thermal")
        i_gvdd_ma = st.number_input("IGVDD [mA]", value=2.5, min_value=0.0, step=0.1)
        v_f = st.number_input("VF (diode) [V]", value=0.7, min_value=0.0, step=0.05)
        v_bst = st.number_input("VBST [V]", value=12.0, min_value=0.0, step=0.1)
        duty = st.slider("Duty for losses", min_value=0.0, max_value=1.0, value=0.5, step=0.01)
        q_p_nc = st.number_input("QP parasitic [nC]", value=5.0, min_value=0.0, step=0.5)

        r_theta_ja = st.number_input("RθJA [°C/W]", value=133.2, min_value=1.0, step=1.0)
        t_j = st.number_input("TJ max [°C]", value=150.0, min_value=-40.0, step=1.0)
        t_a = st.number_input("TA [°C]", value=50.0, min_value=-40.0, step=1.0)

    params = GateDriveParams(
        v_gvdd=v_gvdd,
        v_dh=v_dh,
        v_bstl=v_bstl,
        q_g_total=qg_nc * 1e-9,
        i_bsts=i_bsts_ua * 1e-6,
        i_bst=i_bst_ua * 1e-6,
        d_max=d_max,
        freq_swi_target=fsw_khz * 1e3,
        r_theta_ja=r_theta_ja,
    )

    col1, col2, col3 = st.columns(3)

    try:
        with col1:
            st.subheader("Bootstrap caps")
            delta_v_bst = calculate_max_bootstrap_cap_drop(params, params.v_bstl)
            q_total = total_charge_per_cycle(params)
            c_bst_min = estimate_bootstrap_capacitance_min(params, params.v_bstl)
            c_gvdd_min = estimate_gvdd_capacitance_min(params, params.v_bstl)

            st.metric("ΔVBST max", _fmt(delta_v_bst, "V"))
            st.metric("Q_total / cycle", _fmt(q_total, "C"))
            st.metric("Cboot(min)", _fmt(c_bst_min, "F"))
            st.metric("Cgvdd(min)", _fmt(c_gvdd_min, "F"))

        with col2:
            st.subheader("Peak currents")
            r_gate_rec = estimate_gate_resistor(params)
            i_ghh = peak_gh_pullup_current(params, rghh, r_gate_ext, r_gfet_int)
            i_ghl = peak_gh_pulldown_current(params, rghl, r_gate_ext, r_gfet_int)
            i_glh = peak_gl_pullup_current(params, rglh, r_gate_ext, r_gfet_int)
            i_gll = peak_gl_pulldown_current(params, rgll, r_gate_ext, r_gfet_int)

            st.metric("Rgate (recommended)", f"{r_gate_rec:.3g} Ω")
            st.metric("IGHH peak", _fmt(i_ghh, "A"))
            st.metric("IGHL peak", _fmt(i_ghl, "A"))
            st.metric("IGLH peak", _fmt(i_glh, "A"))
            st.metric("IGLL peak", _fmt(i_gll, "A"))

        with col3:
            st.subheader("Losses + thermal")
            p_qc = estimate_static_power_losses(
                params,
                i_gvdd=i_gvdd_ma * 1e-3,
                i_bst=params.i_bst,
                v_f=v_f,
            )
            p_ibsts = estimate_level_shifter_losses(v_bst, params.i_bsts, duty)
            r_gd_avg = (rghh + rghl) / 2.0
            p_qg = estimate_dynamic_gate_losses(
                params,
                q_g=params.q_g_total,
                r_gd_avg=r_gd_avg,
                r_gate=r_gate_ext,
                r_gfet_int=r_gfet_int,
            )
            p_ls = estimate_level_shifter_dynamic_losses(v_bst, q_p_nc * 1e-9, params.freq_swi_target)
            p_total = estimate_total_driver_power_loss(p_qc, p_ibsts, p_qg, p_ls)

            p_max = estimate_max_allowable_power_dissipation(t_j, t_a, params.r_theta_ja)
            st.metric("P_total", _fmt(p_total, "W"))
            st.metric("P_max", _fmt(p_max, "W"))
            st.metric("Margin", _fmt(p_max - p_total, "W"))

    except ZeroDivisionError:
        st.error("Some inputs caused division by zero (check resistances and ΔVBST).")
    except Exception as e:  # noqa: BLE001
        st.error(f"Calculation error: {e}")


if __name__ == "__main__":
    main()
