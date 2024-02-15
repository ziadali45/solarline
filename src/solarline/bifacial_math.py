"""Bifacial module arithmetic for rear-side gain and mismatch.

Ratios are basis points (bp, 10_000 bp is 100%): albedo is the
share of light the ground reflects, the bifaciality factor is rear
efficiency relative to the front, and the view factor is the share
of reflected light the rear face actually sees.  Power is watts,
energy is watt-hours, irradiance is watts per square metre and
heights are millimetres.  All arithmetic is exact integer
arithmetic; gains are floored so promised energy is never
overstated, and inputs outside a model's band are refused with a
typed error rather than clamped into it.

The model follows one reflected photon's budget: the ground's
albedo decides how much light bounces, soiling dulls that albedo
over a season, the view factor and racking height decide how
much of the bounce the rear face intercepts, the bifaciality
factor decides how much intercepted light becomes power, and
mismatch taxes the string when neighbouring rear faces see
unequal ground.  Each step is a separate function so a design
study can vary one lever at a time and see its exact effect.

Nothing here models temperature, spectrum or angle of incidence;
those belong to the yield and thermal models, which consume the
gain and irradiance figures computed here.  Keeping the rear-side
budget in one place means a single audited set of shares feeds
every downstream estimate instead of each model inventing its
own bifacial assumption.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "albedo_after_soiling_bp",
    "bifacial_yield_wh",
    "elevated_racking_gain_bp",
    "mismatch_loss_bp",
    "rear_irradiance_w_per_m2",
    "rear_side_gain_bp",
]

# Rear-side gain beyond 50% of front yield is not credible even on
# snow over bright ground, so a larger claim is refused as bad input.
_MAX_REAR_GAIN_BP = 5_000


def rear_side_gain_bp(
    albedo_bp: int,
    bifaciality_bp: int,
    view_factor_bp: int,
) -> int:
    """Rear-side gain over front yield, in bp of the front yield.

    Reflected light reaches the rear face through three successive
    shares: the ground reflects the albedo share, the rear face sees
    the view-factor share of that, and it converts at the
    bifaciality share of front efficiency.  The three bp figures
    multiply over 10_000 squared; the result is floored.  A black
    ground, a monofacial module or a blind rear face each honestly
    give zero gain.

    Bright gravel at 3_000 bp albedo under modules with an
    8_000 bp bifaciality factor and a 5_000 bp view factor
    yields 1_200 bp of rear gain, a typical figure for a
    well-sited bifacial field.  A computed gain above the
    credible ceiling means the three shares cannot all be true
    at once -- snow albedo with a perfect view factor, say --
    and is refused rather than promised to a customer.
    """
    validation.require_bp("albedo_bp", albedo_bp)
    validation.require_bp("bifaciality_bp", bifaciality_bp)
    validation.require_bp("view_factor_bp", view_factor_bp)
    reflected = albedo_bp * bifaciality_bp * view_factor_bp
    gain_bp = reflected // 100_000_000
    if gain_bp > _MAX_REAR_GAIN_BP:
        raise InputError("bad_value", "rear-side gain exceeds the credible ceiling")
    return gain_bp


def bifacial_yield_wh(front_yield_wh: int, rear_gain_bp: int) -> int:
    """Total yield: front energy plus the rear-side gain on it.

    The gain is stated against the front yield, so 1_200 bp on a
    500_000 Wh front yield totals 560_000 Wh.  The product is
    floored, never claiming a fractional watt-hour, and a gain above
    the credible ceiling is refused instead of priced in.

    Keeping front yield and gain separate matters commercially:
    the front yield is what a monofacial design would have
    delivered on the same land, so the difference this function
    adds is exactly what the bifacial premium must pay for.
    """
    validation.require_non_negative("front_yield_wh", front_yield_wh)
    validation.require_bp("rear_gain_bp", rear_gain_bp, _MAX_REAR_GAIN_BP)
    return front_yield_wh * (10_000 + rear_gain_bp) // 10_000


def rear_irradiance_w_per_m2(
    front_irradiance_w_per_m2: int,
    albedo_bp: int,
    view_factor_bp: int,
) -> int:
    """Irradiance landing on the rear face, in watts per square metre.

    The ground reflects the albedo share of the front irradiance and
    the rear face intercepts the view-factor share of the reflected
    light; the two bp figures multiply over 10_000 squared.  The
    result is floored.  This is light arriving, before the module's
    bifaciality factor decides how much of it becomes power.

    Under 1_000 watts per square metre of front irradiance,
    3_000 bp albedo and a 5_000 bp view factor put 150 watts
    per square metre on the rear face, the figure a thermal
    model needs because rear light also heats the module.
    """
    validation.require_non_negative("front_irradiance_w_per_m2", front_irradiance_w_per_m2)
    validation.require_bp("albedo_bp", albedo_bp)
    validation.require_bp("view_factor_bp", view_factor_bp)
    reflected = front_irradiance_w_per_m2 * albedo_bp * view_factor_bp
    return reflected // 100_000_000


def elevated_racking_gain_bp(
    height_mm: int,
    reference_height_mm: int,
    max_gain_bp: int,
) -> int:
    """Extra rear gain from raising the racking, saturating at height.

    A higher rear face sees more lit ground, with the benefit
    growing linearly until the reference height, where it reaches
    the stated maximum and saturates: raising the steel further
    buys clearance, not light.  Saturation is the physical model
    here, stated openly, and the gain below the reference height is
    floored.  Zero height earns zero gain.

    The reference height is a site parameter, typically around
    a metre for ground-mount rows: below it the rear face is
    partly blinded by the row in front, above it the whole
    lit strip between rows is visible and extra steel earns
    nothing optical, however much clearance it buys.
    """
    validation.require_non_negative("height_mm", height_mm)
    validation.require_positive("reference_height_mm", reference_height_mm)
    validation.require_bp("max_gain_bp", max_gain_bp, _MAX_REAR_GAIN_BP)
    effective_height = min(height_mm, reference_height_mm)
    return max_gain_bp * effective_height // reference_height_mm


def mismatch_loss_bp(
    output_spread_bp: int,
    coupling_bp: int,
    module_count: int,
) -> int:
    """String mismatch loss from uneven rear illumination, in bp.

    Modules in a string share one current, so the weakest rear face
    drags the rest: the loss is the output spread between strongest
    and weakest module, scaled by how tightly the string couples
    them.  A single module cannot mismatch with itself and loses
    nothing, however uneven its own illumination.  The product is
    floored; identical modules honestly lose zero.

    Rear illumination is inherently uneven -- edge modules see
    open ground, middle modules see the shaded strip -- so this
    loss is the standing tax on bifacial gain, and string
    layouts that group modules by rear exposure lower the
    coupling figure rather than the spread itself.

    A 1_000 bp spread coupled at 5_000 bp across a string costs
    500 bp of output, which can erase a quarter of a typical
    rear-side gain and is the reason module-level electronics
    are marketed hardest to bifacial fields.
    """
    validation.require_bp("output_spread_bp", output_spread_bp)
    validation.require_bp("coupling_bp", coupling_bp)
    validation.require_positive("module_count", module_count)
    if module_count == 1:
        return 0
    return output_spread_bp * coupling_bp // 10_000


def albedo_after_soiling_bp(albedo_bp: int, soiling_loss_bp: int) -> int:
    """Ground albedo left after dust and weathering dull the surface.

    Soiling removes a share of the reflectivity the clean ground
    had: bright gravel at 4_000 bp losing a quarter of its
    reflectivity falls to 3_000 bp.  The remainder is floored, and
    a fully soiled surface honestly reflects nothing.  An albedo
    figure above 10_000 bp would mean the ground creates light and
    is refused.

    The soiling figure here is ground soiling, not module
    soiling: dust settling on gravel, vegetation creeping over
    a bright membrane, or a white roof greying with age.  It is
    why a design albedo is quoted for the maintained surface,
    and why re-gravelling appears in operating budgets.
    """
    validation.require_bp("albedo_bp", albedo_bp)
    validation.require_bp("soiling_loss_bp", soiling_loss_bp)
    return albedo_bp * (10_000 - soiling_loss_bp) // 10_000
