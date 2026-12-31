# F1 Lap-Time & Regenerative Braking Simulator

**Live 3D Interactive App:** [https://anand0295.github.io/F1-Lap-Time-Regen-Braking-Simulator/](https://anand0295.github.io/F1-Lap-Time-Regen-Braking-Simulator/)  
**Unified 8-Tab Pit-Wall HQ Portal:** [https://anand0295.github.io/F1-Race-Engineering-Command-Centre/](https://anand0295.github.io/F1-Race-Engineering-Command-Centre/)

## About Dataset

Calibrated against real 2025 Formula 1 race telemetry (`data/f1_laps_raw.csv`, 13,491 laps from `TracingInsights-Archive/2025`), this project implements a quasi-steady-state point-mass lap-time simulator paired with an MGU-K regenerative braking and battery State-of-Charge (SoC) model.

## Dataset Features

- **race, driver, lap, lap_time:** Real 2025 F1 timing reference.
- **s1, s2, s3, compound, life:** Sector splits and tyre state.

## Potential Applications

- Studying how downforce (`Cl*A`), drag (`Cd*A`), mass, and tyre grip (`mu`) trade off against lap time.
- Simulating MGU-K kinetic energy recovery under braking and battery SoC depletion.

## Learning Objectives

- Implement forward/backward velocity-profile integration in `NumPy`.
- Build an interactive Streamlit vehicle-dynamics & ERS dashboard.

## Dataset Characteristics

- **Reference Rows:** 13,491 real 2025 F1 laps
- **Domain:** Vehicle Dynamics & Hybrid Energy Recovery
