"""Corrección por humedad y absorción de los agregados."""

from dataclasses import dataclass


def calculate_moisture(wet_weight, dry_weight):
    """Moisture content (fraction of dry weight)."""
    return (wet_weight - dry_weight) / dry_weight


def calculate_absorption(sss_weight, dry_weight):
    """Absorption (fraction of dry weight)."""
    return (sss_weight - dry_weight) / dry_weight


def calculate_water_excess_deficit(weight, moisture, absorption):
    """Water correction vs SSS: positive = add water, negative = remove water."""
    return weight * (absorption - moisture)


def calculate_wet_weight(weight, moisture):
    """Dry weight to wet weight."""
    return weight * (1 + moisture)


@dataclass(frozen=True)
class LabSample:
    """Pesos de laboratorio de un agregado (g)."""
    dry_weight: float
    wet_weight: float
    sss_weight: float


@dataclass(frozen=True)
class AggregateCorrection:
    moisture: float           # fracción
    absorption: float         # fracción
    wet_weight_mix: float     # kg/m3 a dosificar
    water_correction: float   # kg/m3 (+ añadir, - quitar)


@dataclass(frozen=True)
class MoistureCorrection:
    gravel: AggregateCorrection
    sand: AggregateCorrection
    total_water_correction: float
    corrected_water: float


def has_valid_dry_weights(gravel, sand):
    return gravel.dry_weight > 0 and sand.dry_weight > 0


def has_negative_design_quantities(gravel_weight, sand_weight, water_content):
    return gravel_weight < 0 or sand_weight < 0 or water_content < 0


def has_suspicious_lab_weights(gravel, sand):
    """True si algún peso húmedo o SSS es menor que el seco."""
    return (
        gravel.wet_weight < gravel.dry_weight
        or sand.wet_weight < sand.dry_weight
        or gravel.sss_weight < gravel.dry_weight
        or sand.sss_weight < sand.dry_weight
    )


def correct_aggregate(design_weight, sample):
    moisture = calculate_moisture(sample.wet_weight, sample.dry_weight)
    absorption = calculate_absorption(sample.sss_weight, sample.dry_weight)
    return AggregateCorrection(
        moisture=moisture,
        absorption=absorption,
        wet_weight_mix=calculate_wet_weight(design_weight, moisture),
        water_correction=calculate_water_excess_deficit(design_weight, moisture, absorption),
    )


def correct_for_moisture(gravel_weight, sand_weight, water_content, gravel_sample, sand_sample):
    """Pesos húmedos a dosificar y agua corregida, base 1 m3 de concreto."""
    gravel = correct_aggregate(gravel_weight, gravel_sample)
    sand = correct_aggregate(sand_weight, sand_sample)
    total = gravel.water_correction + sand.water_correction
    return MoistureCorrection(
        gravel=gravel,
        sand=sand,
        total_water_correction=total,
        corrected_water=water_content + total,
    )
