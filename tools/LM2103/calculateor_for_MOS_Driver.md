# UI / Usage

## CLI

Run the calculator from the package:

```powershell
cd c:\Git-Clone\stepper_driver_FOC\tools\LM2103
python -m lm2103_driver_calc.cli --help
python -m lm2103_driver_calc.cli --qg-nc 30 --fsw-khz 50 --v-gvdd 12
```

## Web UI (Streamlit)

Install the optional UI dependency and start the local app:

```powershell
cd c:\Git-Clone\stepper_driver_FOC\tools\LM2103
python -m pip install -e .[ui]
streamlit run lm2103_driver_calc\app_streamlit.py
```

This is a helper tools for designing the MOSFET Driver Ref. LM2103
