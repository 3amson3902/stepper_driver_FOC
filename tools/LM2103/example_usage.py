"""Tiny example showing how to use the LM2103 gate-drive helper.

Adjust the numbers to match the MOSFET you choose and
your desired switching speed.
"""

from tools.LM2103.lm2103_driver_calc.equation import GateDriveParams, estimate_gate_resistor


def main() -> None:
    # Example values (replace with your actual datasheet numbers):
    v_gvdd = 12.0  # V
    q_g_nC = 30.0   # nC, from MOSFET gate charge curve

    params = GateDriveParams(
        v_gvdd=v_gvdd,
        q_g_total=q_g_nC * 1e-9,  # convert nC -> C
    )

    r_gate = estimate_gate_resistor(params)
    print(f"Estimated gate resistor: {r_gate:.2f} ohms")


if __name__ == "__main__":
    main()
