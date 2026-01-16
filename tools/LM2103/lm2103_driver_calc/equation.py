"""Gate-drive helper functions for LM2103-based MOSFET stages.
Estimate the maximum allowable power dissipation for the LM2103 driver IC.
    Maximum junction temperature in degrees Celsius.
    Typical value is 150°C for the LM2103.
    Depends on package type and PCB layout.
    Maximum allowable power dissipation in watts.
Notes
-----
This calculation determines the thermal limit of the driver IC.
Ensure that the total power dissipation (sum of static, dynamic,
and switching losses) remains below this value with appropriate
safety margin.

All formulas are kept explicit and simple so you can cross-check
against the LM2103 datasheet and your own spreadsheet.

No values are hard-coded; you must pass in what you read from
the datasheet (gate charge, desired rise time, etc.).
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class GateDriveParams:
    """Parameters for sizing the gate resistor.

    Attributes
    ----------
    v_dd : float
        Gate drive voltage in volts.
    q_g_total : float
        Total gate charge at the chosen Vgs in coulombs.
        (Often given in nC in the MOSFET datasheet; convert before use.)
    freq_swi_target : float
        Target switching frequency in Hz.
    v_dh : float
        Forward drop of the bootstrap diode in volts.
        Typical value is about 0.7 V for a silicon diode.
    v_gvdd : float
        Gate drive supply voltage in volts.
        Typical value is 12 V.
    v_bstl : float
        UVLO threshold voltage for LM2103 in volts.
    """

    v_dd: float = 12.0  # V, gate drive voltage
    q_g_total: float = 17e-9  # C, total gate charge
    i_bsts: float = 33.3e-6  # A, quiescent current
    d_max: float = 0.95  # maximum duty cycle
    i_bst: float = 150e-6  # A, bootstrap leakage current
    freq_swi_target: float  = 50e3  # Hz, target switching frequency
    v_dh: float = 0.7  # V, typical forward drop of bootstrap diode
    v_gvdd: float = 12.0  # V, typical gate drive supply voltage
    v_bstl: float = 7.75  # V, UVLO threshold for LM2103
    r_theta_ja: float = 133.2 # °C/W, junction-to-ambient thermal resistance

"""
Following the LM2103 datasheet's gate drive recommendations.
"""
def estimate_gate_resistor(params: GateDriveParams) -> float:
    """
    A bootstrap resistor RBOOT in series with the bootstrap diode is recommended to 
    reduce the inrush current in DBOOT and limit the ramp up slew rate of voltage of 
    VBST-SH during each switching cycle, especially when the SH pin has excessive negative 
    transient voltage. RBOOT recommended value is between 2 Ω and 10 Ω depending on diode 
    selection. A current limiting resistor of 2.2 Ω is selected to limit inrush current of bootstrap diode
    """
    r_gate = 2.2  # ohms, typical recommended value
    
    return r_gate

def estimated_peak_current(params: GateDriveParams) -> float:
    """
    8.2.2.1 Select External Bootstrap Diode and Its Series Resistor
    
    Estimate the peak gate drive current.

    """
    i_d_boot_peak = (params.v_gvdd - params.v_dh) / estimate_gate_resistor(params)
    
    return i_d_boot_peak

def calculate_max_bootstrap_cap_drop(params: GateDriveParams, v_bstl: float) -> float:
    """
    8.2.2.2 Select Bootstrap and GVDD Capacitor
    The  bootstrap  capacitor  must  maintain  the  VBST-SH  voltage  above  the  UVLO  
    threshold  for  normal  operation. Calculate the maximum allowable drop across the bootstrap 
    capacitor with this formula:
    
    Parameters
    ----------
    params : GateDriveParams
        Gate drive parameters.
    v_bstl : float
        UVLO threshold voltage for LM2103 in volts.
    
    Returns
    -------
    float
        Maximum allowable voltage drop across bootstrap capacitor in volts.
    """
    delta_v_bst = params.v_gvdd - params.v_dh - v_bstl  # V, UVLO threshold for LM2103
    return delta_v_bst

def total_charge_per_cycle(params: GateDriveParams) -> float:
    """
    Calculate the total charge needed from the bootstrap capacitor per switching cycle.

    Parameters
    ----------
    params : GateDriveParams
        Gate drive parameters.

    Returns
    -------
    float
        Total charge needed per switching cycle in coulombs.
    
    Source: LM2103 datasheet section - 8.2.2.2 Select Bootstrap and GVDD Capacitor - Equation 3
    """
    q_total = params.q_g_total + (params.i_bsts * params.d_max / params.freq_swi_target) + (params.i_bst / params.freq_swi_target)  # C, total gate charge
    return q_total

def estimate_bootstrap_capacitance_min(params: GateDriveParams, v_bstl: float) -> float:
    """
    Estimate the required bootstrap capacitance.
    Parameters
    ----------
    params : GateDriveParams
        Gate drive parameters.
    """
    delta_v_bst = calculate_max_bootstrap_cap_drop(params, v_bstl)
    q_total = total_charge_per_cycle(params)
    c_bst_min = q_total / delta_v_bst  # F, bootstrap capacitance
    return c_bst_min

def estimate_gvdd_capacitance_min(params: GateDriveParams, v_bstl: float) -> float:
    """
    Estimate the required GVDD capacitance.
    Parameters
    ----------
    params : GateDriveParams
        Gate drive parameters.
    """
    c_gvdd_min = estimate_bootstrap_capacitance_min(params, v_bstl) * 10  # F, GVDD capacitance
    return c_gvdd_min

def peak_gh_pullup_current(params: GateDriveParams, r_ghh: float, r_gate: float, r_gfet_int: float) -> float:
    """
    Estimate the peak gate drive pull-up current for the high-side driver (GH).

    Parameters
    ----------
    params : GateDriveParams
        Gate drive parameters.
    r_ghh : float
        Gate driver internal GH pullup resistance in ohms.
        Estimated from testing conditions: RGHH = VGH_H / IGH
    r_gate : float
        External gate drive resistance in ohms.
    r_gfet_int : float
        MOSFET internal gate resistance in ohms.
        Provided by transistor datasheet.

    Returns
    -------
    float
        Peak gate drive pull-up current in amperes.
    
    Source: LM2103 datasheet section 8.2.2.3 - Equation 8
    IGHH = (VGVDD - VDH) / (RGHH + RGATE + RGFET_INT)
    """
    i_ghh = (params.v_gvdd - params.v_dh) / (r_ghh + r_gate + r_gfet_int)
    return i_ghh

def peak_gh_pulldown_current(params: GateDriveParams, r_ghl: float, r_gate: float, r_gfet_int: float) -> float:
    """
    Estimate the peak gate drive pull-down current for the high-side driver (GH).

    Parameters
    ----------
    params : GateDriveParams
        Gate drive parameters.
    r_ghl : float
        Gate driver internal GH pulldown resistance in ohms.
        Estimated from testing conditions: RGHL = VGH_L / IGH
    r_gate : float
        External gate drive resistance in ohms.
    r_gfet_int : float
        MOSFET internal gate resistance in ohms.
        Provided by transistor datasheet.

    Returns
    -------
    float
        Peak gate drive pull-down current in amperes.
    
    Source: LM2103 datasheet section 8.2.2.3 - Equation 9
    IGHL = (VGVDD - VDH) / (RGHL + RGATE + RGFET_INT)
    """
    i_ghl = (params.v_gvdd - params.v_dh) / (r_ghl + r_gate + r_gfet_int)
    return i_ghl

def peak_gl_pullup_current(params: GateDriveParams, r_glh: float, r_gate: float, r_gfet_int: float) -> float:
    """
    Estimate the peak gate drive pull-up current for the low-side driver (GL).

    Parameters
    ----------
    params : GateDriveParams
        Gate drive parameters.
    r_glh : float
        Gate driver internal GL pullup resistance in ohms.
        Estimated from testing conditions: RGLH = VGL_H / IGL
    r_gate : float
        External gate drive resistance in ohms.
    r_gfet_int : float
        MOSFET internal gate resistance in ohms.
        Provided by transistor datasheet.

    Returns
    -------
    float
        Peak gate drive pull-up current in amperes.
    
    Source: LM2103 datasheet section 8.2.2.3 - Equation 10
    IGLH = VGVDD / (RGLH + RGATE + RGFET_INT)
    """
    i_glh = params.v_gvdd / (r_glh + r_gate + r_gfet_int)
    return i_glh

def peak_gl_pulldown_current(params: GateDriveParams, r_gll: float, r_gate: float, r_gfet_int: float) -> float:
    """
    Estimate the peak gate drive pull-down current for the low-side driver (GL).
    Parameters
    ----------
    params : GateDriveParams
        Gate drive parameters.
    r_gll : float
        Gate driver internal GL pulldown resistance in ohms.
        Estimated from testing conditions: RGLL = VGL_L / IGL
    r_gate : float
        External gate drive resistance in ohms.
    r_gfet_int : float
        MOSFET internal gate resistance in ohms.
        Provided by transistor datasheet.
    Returns
    -------
    float
        Peak gate drive pull-down current in amperes.
    Source: LM2103 datasheet section 8.2.2.3 - Equation 11
    IGHL = VGVDD / (RGLL + RGATE + RGFET_INT)
    """
    i_gll = params.v_gvdd / (r_gll + r_gate + r_gfet_int)
    return i_gll

def estimate_static_power_losses(params: GateDriveParams, i_gvdd: float, i_bst: float, v_f: float) -> float:
    """
    Estimate the static power losses in the gate drive stage.

    Parameters
    ----------
    params : GateDriveParams
        Gate drive parameters.
    i_gvdd : float
        Quiescent current from GVDD supply in amperes.
    i_bst : float
        Bootstrap leakage current in amperes.
    v_f : float
        Forward voltage drop of bootstrap diode in volts.

    Returns
    -------
    float
        Estimated static power losses in watts.
    
    Source: LM2103 datasheet section 8.2.2.4 - Equation 12
    PQC = VGVDD × IGVDD + (VGVDD – VF) × IBST
    """
    p_qc = params.v_gvdd * i_gvdd + (params.v_gvdd - v_f) * i_bst
    return p_qc

def estimate_level_shifter_losses(v_bst: float, i_bsts: float, duty_cycle: float) -> float:
    """
    Estimate the level-shifter losses due to high-side leakage current.

    Parameters
    ----------
    v_bst : float
        Bootstrap voltage in volts (VBST).
    i_bsts : float
        High-side leakage current IBSTS in amperes.
    duty_cycle : float
        High-side switch duty cycle (0 to 1).

    Returns
    -------
    float
        Estimated level-shifter power losses in watts.
    
    Source: LM2103 datasheet section 8.2.2.4 - Equation 13
    PIBSTS = VBST × IBSTS × D
    """
    p_ibsts = v_bst * i_bsts * duty_cycle
    return p_ibsts

def estimate_dynamic_gate_losses(params: GateDriveParams, q_g: float, r_gd_avg: float, r_gate: float, r_gfet_int: float) -> float:
    """
    Estimate the dynamic losses due to FET gate charge.

    Parameters
    ----------
    params : GateDriveParams
        Gate drive parameters.
    q_g : float
        Total FET gate charge in coulombs.
    r_gd_avg : float
        Average value of pullup and pulldown resistor in ohms.
    r_gate : float
        External gate drive resistance in ohms.
    r_gfet_int : float
        MOSFET internal gate resistance in ohms.

    Returns
    -------
    float
        Estimated dynamic gate power losses in watts.
    
    Source: LM2103 datasheet section 8.2.2.4 - Equation 14
    PQG1&2 = 2 × VGVDD × QG × fSW × RGD_R / (RGD_R + RGATE + RGFET_INT)
    """
    p_qg = 2 * params.v_gvdd * q_g * params.freq_swi_target * r_gd_avg / (r_gd_avg + r_gate + r_gfet_int)
    return p_qg

def estimate_level_shifter_dynamic_losses(v_bst: float, q_p: float, freq_sw: float) -> float:
    """
    Estimate the level-shifter dynamic losses during high-side switching.

    Parameters
    ----------
    v_bst : float
        Bootstrap voltage in volts (VBST).
    q_p : float
        Parasitic charge on level-shifter in coulombs.
    freq_sw : float
        Switching frequency in Hz.

    Returns
    -------
    float
        Estimated level-shifter dynamic power losses in watts.
    
    Source: LM2103 datasheet section 8.2.2.4 - Equation 15
    PLS = VBST × QP × fSW
    """
    p_ls = v_bst * q_p * freq_sw
    return p_ls

def estimate_total_driver_power_loss(p_qc: float, p_ibsts: float, p_qg: float, p_ls: float) -> float:
    """
    Calculate the total driver IC power dissipation.

    Parameters
    ----------
    p_qc : float
        Static power losses in watts.
    p_ibsts : float
        Level-shifter losses in watts.
    p_qg : float
        Dynamic gate losses in watts.
    p_ls : float
        Level-shifter dynamic losses in watts.

    Returns
    -------
    float
        Total driver power dissipation in watts.
    """
    p_total = p_qc + p_ibsts + p_qg + p_ls
    return p_total

def estimate_max_allowable_power_dissipation(t_j: float, t_a: float, r_theta_ja: float) -> float:
    """Estimate the maximum allowable power dissipation for a given ambient temperature.

    Source: LM2103 datasheet section 8.2.2.4 - Equation 16
    $P_{max} = (T_J - T_A) / R_{\theta JA}$
    """
    p_max = (t_j - t_a) / r_theta_ja
    return p_max