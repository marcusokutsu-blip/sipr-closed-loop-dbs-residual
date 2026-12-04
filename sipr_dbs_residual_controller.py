"""
SIPR Residual Controller for Closed-Loop DBS / Neuromodulation
Constitutive software-only layer.

Builds on biomarkers from:
- Scangos et al. Nat Med 2021 (gamma residual)
- Reimer et al. Sci Transl Med 2024 (evidence-accumulation residual)
- Medtronic ADAPT-PD (beta-power residual)
- UCLA sleep closed-loop (oscillatory residual)

No fifth face. Constitutive only. Not a clinical claim.
"""

from dataclasses import dataclass
from typing import Literal
import numpy as np

Map = Literal["id", "C", "tau", "tauC"]
MAPS = ("id", "C", "tau", "tauC")

@dataclass
class ResidualToken:
    """One residual token under the four Klein maps."""
    map_index: Map
    residual: float          # signed residual magnitude
    partner: float           # partner residual
    booked: float = 0.0      # booked portion after acceptance
    remainder: float = 0.0   # leftover booked to E_SIPR
    kappa: float = 0.0       # snap-cost floor
    accepted: bool = False
    G: float = 0.0           # gradient residual (0–1 headroom)

def dual_inverse(m: Map) -> Map:
    """Involution: each map is its own inverse under Klein group."""
    return m  # Klein group is involutory for these generators in the constitutive reading

def residual_step(token: ResidualToken, kappa_floor: float = 0.05) -> ResidualToken:
    """
    Constitutive residual operation:
    select map → post against partner → recover under inverse →
    compare to κ floor → book leftover.
    """
    # Post residual against partner (simple difference residual)
    posted = token.residual - token.partner
    # Recover under inverse (identity recovery in this constitutive sketch)
    recovered = posted
    # Gate against κ floor
    token.kappa = abs(recovered)
    token.accepted = token.kappa > kappa_floor
    if token.accepted:
        # Book the recoverable portion; remainder to E_SIPR
        token.booked = recovered * (1.0 - token.G)
        token.remainder = recovered * token.G
    else:
        token.booked = 0.0
        token.remainder = recovered
    return token

def safety_ceiling(token: ResidualToken, charge_wall: float = 1.0, thermal_wall: float = 1.0) -> bool:
    """Hard gate: refuse if residual would approach host walls."""
    energy_proxy = abs(token.booked) * (1.0 + token.G)
    return energy_proxy < min(charge_wall, thermal_wall)

def flatten_amplify(token: ResidualToken, scale: float = 1.0) -> ResidualToken:
    """Boost weak residual when headroom (low G) allows."""
    if token.G < 0.3 and not token.accepted:
        token.residual *= (1.0 + scale * (1.0 - token.G))
        token = residual_step(token)
    return token

def run_synthetic_demo(
    n_steps: int = 500,
    residual_type: str = "beta",
    kappa_floor: float = 0.08,
    seed: int = 42,
) -> dict:
    """
    Synthetic demo for the four biomarker classes.
    Returns reconstructible fraction, energy, and acceptance rate.
    """
    rng = np.random.default_rng(seed)
    if residual_type == "beta":
        # ADAPT-PD style beta-power residual
        base = 0.4 + 0.3 * np.sin(np.linspace(0, 20, n_steps)) + rng.normal(0, 0.1, n_steps)
    elif residual_type == "gamma":
        # Scangos style gamma bursts
        base = 0.2 + 0.5 * (rng.random(n_steps) > 0.85) + rng.normal(0, 0.08, n_steps)
    elif residual_type == "cognitive":
        # Reimer style evidence-accumulation residual
        base = 0.3 + 0.25 * np.cos(np.linspace(0, 15, n_steps)) + rng.normal(0, 0.12, n_steps)
    else:
        # sleep / oscillatory
        base = 0.25 + 0.2 * np.sin(np.linspace(0, 30, n_steps)) + rng.normal(0, 0.09, n_steps)

    accepted = 0
    reconstructible = 0.0
    energy = 0.0
    for i in range(n_steps):
        token = ResidualToken(
            map_index="id",
            residual=float(base[i]),
            partner=0.25,  # target residual
            G=float(rng.uniform(0.0, 0.4)),
        )
        token = residual_step(token, kappa_floor)
        if safety_ceiling(token):
            if token.accepted:
                accepted += 1
                reconstructible += abs(token.booked)
                energy += abs(token.booked)
        else:
            # refused by safety ceiling
            pass

    return {
        "residual_type": residual_type,
        "steps": n_steps,
        "accepted_fraction": accepted / n_steps,
        "mean_reconstructible": reconstructible / max(accepted, 1),
        "total_energy_proxy": energy,
        "kappa_floor": kappa_floor,
    }

if __name__ == "__main__":
    print("SIPR Closed-Loop DBS Residual Controller (constitutive demo)")
    for rtype in ("beta", "gamma", "cognitive", "sleep"):
        result = run_synthetic_demo(residual_type=rtype)
        print(f"{rtype:12s}  accepted={result['accepted_fraction']:.3f}  "
              f"recon={result['mean_reconstructible']:.3f}  energy={result['total_energy_proxy']:.2f}")
