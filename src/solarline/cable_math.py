"""Cable sizing arithmetic for DC strings and AC feeders.

Lengths are whole metres, currents integer milliamps, resistances
integer milliohms per metre and voltages integer millivolts unless a
name says otherwise. Every result is an exact integer computed with
floor division, except conductor sizing which rounds up so the stated
drop limit is never understated. Out-of-range inputs are refused with
a typed error, never silently clamped to a plausible value.
"""

from __future__ import annotations

from solarline import errors, validation


def voltage_drop_mv(length_m: int, current_ma: int, resistance_mohm_per_m: int) -> int:
    """Round-trip resistive drop along a two-conductor cable run.

    Both the outgoing and return conductors carry the current, so
    the one-way length is doubled before applying resistance.
    """
    validation.require_non_negative("length_m", length_m)
    validation.require_non_negative("current_ma", current_ma)
    validation.require_non_negative("resistance_mohm_per_m", resistance_mohm_per_m)
    return 2 * length_m * current_ma * resistance_mohm_per_m // 1000


def cable_loss_wh(length_m: int, current_ma: int, resistance_mohm_per_m: int, hours: int) -> int:
    """Energy dissipated as heat in both conductors over whole hours.

    Loss follows current squared times total loop resistance; the
    milliamp and milliohm scales fold into one exact divisor.
    """
    validation.require_non_negative("length_m", length_m)
    validation.require_non_negative("current_ma", current_ma)
    validation.require_non_negative("resistance_mohm_per_m", resistance_mohm_per_m)
    validation.require_non_negative("hours", hours)
    numerator = current_ma * current_ma * 2 * length_m * resistance_mohm_per_m * hours
    return numerator // 1_000_000_000


def required_conductor_mm2(
    length_m: int,
    current_ma: int,
    max_drop_mv: int,
    resistivity_mohm_mm2_per_m_x10: int,
) -> int:
    """Smallest whole square millimetres keeping drop within the limit.

    Resistivity is stated in tenths of a milliohm square millimetre per
    metre, so copper at 17.5 is passed as 175. The area rounds up.
    """
    validation.require_positive("length_m", length_m)
    validation.require_positive("current_ma", current_ma)
    validation.require_positive("max_drop_mv", max_drop_mv)
    validation.require_positive("resistivity_mohm_mm2_per_m_x10", resistivity_mohm_mm2_per_m_x10)
    numerator = current_ma * 2 * length_m * resistivity_mohm_mm2_per_m_x10
    denominator = 10000 * max_drop_mv
    return -(-numerator // denominator)


def parallel_run_current_ma(total_current_ma: int, runs: int) -> int:
    """Current each parallel run must carry when sharing is even.

    The share rounds up so a run is never sized below its portion.
    """
    validation.require_non_negative("total_current_ma", total_current_ma)
    validation.require_positive("runs", runs)
    return -(-total_current_ma // runs)


def conduit_fill_bp(cable_area_mm2: int, conduit_inner_area_mm2: int) -> int:
    """Occupied share of conduit bore, refusing a physical overfill.

    Areas are whole square millimetres already summed over every
    cable in the conduit; a share above the bore cannot be built.
    """
    validation.require_non_negative("cable_area_mm2", cable_area_mm2)
    validation.require_positive("conduit_inner_area_mm2", conduit_inner_area_mm2)
    if cable_area_mm2 > conduit_inner_area_mm2:
        raise errors.InputError("conduit_overfilled", "cable area exceeds conduit inner area")
    return cable_area_mm2 * 10000 // conduit_inner_area_mm2


def tray_loading_g_per_m(total_mass_kg: int, tray_length_m: int) -> int:
    """Mean cable mass carried by each metre of tray, in grams.

    Total mass is whole kilograms over the full tray length; the
    result floors, so a part gram per metre is not invented.
    """
    validation.require_non_negative("total_mass_kg", total_mass_kg)
    validation.require_positive("tray_length_m", tray_length_m)
    return total_mass_kg * 1000 // tray_length_m


def termination_torque_adequacy_bp(applied_torque_nm_x10: int, required_nm_x10: int) -> int:
    """Applied termination torque as basis points of the required torque.

    Torque is tenths of a newton metre on both sides. Values above
    10000 bp state over-torque and are reported, not capped.
    """
    validation.require_non_negative("applied_torque_nm_x10", applied_torque_nm_x10)
    validation.require_positive("required_nm_x10", required_nm_x10)
    return applied_torque_nm_x10 * 10000 // required_nm_x10


def insulation_test_voltage_v(system_voltage_v: int) -> int:
    """Stated test voltage of twice system voltage plus one kilovolt.

    This is the insulation test level for the stated model only;
    systems above ten kilovolts are outside its scope and refused.
    """
    validation.require_positive("system_voltage_v", system_voltage_v)
    if system_voltage_v > 10000:
        raise errors.InputError("system_voltage_too_high", "system_voltage_v must not exceed 10000")
    return 2 * system_voltage_v + 1000


def earth_conductor_mm2(phase_mm2: int) -> int:
    """Protective conductor area under the stated stepped sizing rule.

    Up to 16 mm2 the earth matches the phase, up to 35 mm2 it stays at
    16 mm2, and above that it is half the phase area rounded up.
    """
    validation.require_positive("phase_mm2", phase_mm2)
    if phase_mm2 <= 16:
        return phase_mm2
    if phase_mm2 <= 35:
        return 16
    return -(-phase_mm2 // 2)


def dc_pair_loss_wh(drop_mv: int, current_ma: int, hours: int) -> int:
    """Energy lost in a DC pair from its measured drop and current.

    Millivolts times milliamps is microwatts, so watt-hours over
    whole hours divide by one million exactly.
    """
    validation.require_non_negative("drop_mv", drop_mv)
    validation.require_non_negative("current_ma", current_ma)
    validation.require_non_negative("hours", hours)
    return drop_mv * current_ma * hours // 1_000_000


def ac_three_phase_drop_mv(
    length_m: int,
    current_ma: int,
    resistance_mohm_per_m: int,
    power_factor_bp: int,
) -> int:
    """Line-to-line drop using root three approximated as 1732/1000.

    The approximation is stated in the open and the power factor
    scales the resistive component in basis points.
    """
    validation.require_non_negative("length_m", length_m)
    validation.require_non_negative("current_ma", current_ma)
    validation.require_non_negative("resistance_mohm_per_m", resistance_mohm_per_m)
    validation.require_bp("power_factor_bp", power_factor_bp)
    numerator = 1732 * length_m * current_ma * resistance_mohm_per_m * power_factor_bp
    return numerator // 10_000_000_000


def temperature_correction_factor_bp(ambient_c: int, rated_c: int, coeff_bp_per_c: int) -> int:
    """Ampacity factor derated linearly above the rated temperature.

    At or below the rating the factor is a full 10000 bp by the stated
    model; a derating that would erase ampacity entirely is refused.
    """
    if ambient_c < -40 or ambient_c > 100:
        raise errors.InputError("ambient_c_out_of_range", "ambient_c must lie between -40 and 100")
    validation.require_non_negative("rated_c", rated_c)
    if rated_c > 100:
        raise errors.InputError("rated_c_out_of_range", "rated_c must not exceed 100")
    validation.require_non_negative("coeff_bp_per_c", coeff_bp_per_c)
    excess_c = ambient_c - rated_c
    if excess_c <= 0:
        return 10000
    factor_bp = 10000 - coeff_bp_per_c * excess_c
    if factor_bp <= 0:
        raise errors.InputError(
            "derating_erases_ampacity", "temperature derating leaves no ampacity"
        )
    return factor_bp
