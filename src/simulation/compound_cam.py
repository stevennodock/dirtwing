"""
Compound Cam Profile Model for DirtWing.

Models the eccentric cam system (compound bow principle) that transforms
the linear force-displacement curve of the fiberglass blade into a 
non-linear curve with let-off.

The cam profile r(θ) is the primary optimization variable.
"""

import numpy as np
from dataclasses import dataclass
from typing import Tuple


@dataclass
class CamParams:
    """Parameters for compound cam system."""
    num_points: int = 64          # Discretization of r(θ)
    r_min_mm: float = 20.0        # Minimum cam radius
    r_max_mm: float = 60.0        # Maximum cam radius
    cable_r_mm: float = 15.0      # Cable attachment radius
    let_off_target: float = 0.75  # Target let-off ratio (75%)
    peak_force_N: float = 1200.0  # Target peak force
    valley_force_N: float = 250.0 # Target valley force
    draw_length_mm: float = 150.0 # Total draw length


@dataclass 
class BladeParams:
    """Parameters for fiberglass blade spring."""
    length_mm: float = 500.0
    width_mm: float = 50.0
    thickness_min_mm: float = 8.0
    thickness_max_mm: float = 14.0
    E_modulus_GPa: float = 55.0   # S-glass
    

def cam_profile_default(params: CamParams) -> np.ndarray:
    """
    Generate a default asymmetric eccentric cam profile.
    
    Returns:
        r_profile: array of shape (num_points,) — radius at each angle
    """
    theta = np.linspace(0, 2 * np.pi, params.num_points, endpoint=False)
    
    # Asymmetric eccentric: different ramp rates for compression vs release
    r_mean = (params.r_min_mm + params.r_max_mm) / 2
    r_amp = (params.r_max_mm - params.r_min_mm) / 2
    
    # Compression phase (0 to π): gradual ramp
    # Release phase (π to 2π): steeper ramp (catapult effect)
    asymmetry = 0.3  # 0 = symmetric, 1 = max asymmetry
    
    r_profile = r_mean + r_amp * np.sin(theta - asymmetry * np.sin(theta))
    
    return r_profile


def force_displacement_curve(
    cam_profile: np.ndarray,
    blade_params: BladeParams,
    cam_params: CamParams,
    num_displacement_points: int = 100
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Compute the force-displacement curve F(x) resulting from 
    the cam profile acting on the blade spring.
    
    The cam transforms the blade's linear F = k*x into a non-linear
    curve through the variable mechanical advantage r_eff(θ) / r_cable.
    
    Args:
        cam_profile: array of cam radii r(θ)
        blade_params: blade spring parameters
        cam_params: cam system parameters
        
    Returns:
        displacement: array of displacements (mm)
        force: array of forces (N)
    """
    # Simplified blade stiffness (cantilever beam)
    # k = 3EI / L³ where I = w*t³/12
    t_avg = (blade_params.thickness_min_mm + blade_params.thickness_max_mm) / 2
    I = blade_params.width_mm * t_avg**3 / 12  # mm⁴
    E = blade_params.E_modulus_GPa * 1e3  # GPa → N/mm²
    k_blade = 3 * E * I / blade_params.length_mm**3  # N/mm
    
    displacement = np.linspace(0, cam_params.draw_length_mm, num_displacement_points)
    
    # Map displacement to cam angle
    # Simplified: θ = (x / draw_length) * 2π  
    theta = (displacement / cam_params.draw_length_mm) * 2 * np.pi
    
    # Interpolate cam radius at each angle
    theta_points = np.linspace(0, 2 * np.pi, len(cam_profile), endpoint=False)
    r_effective = np.interp(theta, theta_points, cam_profile, period=2*np.pi)
    
    # Mechanical advantage: F_pilot = F_blade * (r_eff / r_cable)
    # F_blade = k_blade * x_blade (blade compression)
    # x_blade ≈ x * (r_cable / r_eff) (geometric coupling)
    
    x_blade = displacement * (cam_params.cable_r_mm / r_effective)
    F_blade = k_blade * x_blade
    F_pilot = F_blade * (r_effective / cam_params.cable_r_mm)
    
    return displacement, F_pilot


def compute_let_off(displacement: np.ndarray, force: np.ndarray) -> dict:
    """
    Compute let-off metrics from a force-displacement curve.
    
    Returns:
        dict with peak_force, valley_force, let_off_ratio, 
        peak_position, valley_position
    """
    peak_idx = np.argmax(force)
    # Valley = minimum force after peak
    valley_idx = peak_idx + np.argmin(force[peak_idx:]) if peak_idx < len(force) - 1 else peak_idx
    
    peak_force = force[peak_idx]
    valley_force = force[valley_idx]
    let_off_ratio = 1.0 - (valley_force / peak_force) if peak_force > 0 else 0.0
    
    return {
        "peak_force_N": float(peak_force),
        "valley_force_N": float(valley_force),
        "let_off_ratio": float(let_off_ratio),
        "peak_position_mm": float(displacement[peak_idx]),
        "valley_position_mm": float(displacement[valley_idx]),
    }


if __name__ == "__main__":
    # Quick test
    cam_p = CamParams()
    blade_p = BladeParams()
    
    profile = cam_profile_default(cam_p)
    x, F = force_displacement_curve(profile, blade_p, cam_p)
    metrics = compute_let_off(x, F)
    
    print("DirtWing — Compound Cam Model")
    print(f"  Blade stiffness (approx): {3 * 55e3 * 50 * 11**3 / 12 / 500**3:.1f} N/mm")
    print(f"  Peak force:    {metrics['peak_force_N']:.0f} N at {metrics['peak_position_mm']:.0f} mm")
    print(f"  Valley force:  {metrics['valley_force_N']:.0f} N at {metrics['valley_position_mm']:.0f} mm")
    print(f"  Let-off ratio: {metrics['let_off_ratio']*100:.1f}%")
