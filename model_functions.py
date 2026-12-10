"""Core functions for the hypothetical ammonia process-pipeline model.

The functions implement:
1. Faraday-law conversion of corrosion current density to uniform penetration rate.
2. ASME B31.3-2024 straight-pipe pressure-thickness screening equation.
3. One-parameter Weibull reliability calculations with fixed shape parameter.
"""
import numpy as np

K1_ASTMG102 = 3.27e-3  # mm/year conversion constant for i_corr in uA/cm2, EW, rho

def corrosion_rate_mm_month(i_corr_uA_cm2, equivalent_weight_g_eq, density_g_cm3):
    if i_corr_uA_cm2 < 0:
        raise ValueError("i_corr must be non-negative.")
    return (K1_ASTMG102 * i_corr_uA_cm2 * equivalent_weight_g_eq / density_g_cm3) / 12.0

def pressure_design_thickness_mm(P_MPa, D_mm, S_MPa, E=1.0, W=1.0, Y=0.4):
    denominator = 2.0 * (S_MPa * E * W + P_MPa * Y)
    if denominator <= 0:
        raise ValueError("Pressure design equation denominator must be positive.")
    return P_MPa * D_mm / denominator

def weibull_reliability(time_months, eta_months, beta):
    if eta_months <= 0 or beta <= 0:
        raise ValueError("eta and beta must be positive.")
    time_months = np.asarray(time_months, dtype=float)
    return np.exp(-np.power(time_months / eta_months, beta))

def weibull_pof(time_months, eta_months, beta):
    return 1.0 - weibull_reliability(time_months, eta_months, beta)

def weibull_trigger_time(eta_months, beta, p_star):
    if eta_months <= 0 or beta <= 0 or not 0 < p_star < 1:
        raise ValueError("Invalid Weibull parameter or PoF threshold.")
    return eta_months * (-np.log(1.0 - p_star)) ** (1.0 / beta)
