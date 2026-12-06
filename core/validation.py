"""Revisión de rangos típicos de los datos de entrada, sin dependencias de interfaz.

No bloquea el diseño: devuelve avisos cuando un dato es posible pero raro para
concreto de peso normal (por ejemplo, un módulo de finura de 5 o un asentamiento
de 14 cm), que suele indicar un error de digitación o de unidades.

Los rangos son orientativos, tomados de valores habituales en laboratorio y de
los límites de ASTM C33 / ACI 211.1. Un dato fuera de rango puede ser correcto:
el aviso solo pide revisarlo.
"""

from dataclasses import dataclass

from .moisture import calculate_absorption, calculate_moisture


@dataclass(frozen=True)
class TypicalRange:
    label: str
    low: float
    high: float
    unit: str
    hint: str          # por qué importa o qué revisar


# Campos del formulario -> rango típico
TYPICAL_RANGES = {
    "sand_mf": TypicalRange("Módulo de finura de la arena", 2.3, 3.1, "",
                            "ASTM C33 pide entre 2.3 y 3.1; fuera de ahí la tabla b/b0 no aplica bien."),
    "gravel_muc": TypicalRange("Masa unitaria compacta de la grava", 1350, 1800, "kg/m³",
                               "Valores fuera de este rango sugieren agregado liviano/pesado o un error de unidades."),
    "gravel_dg": TypicalRange("Densidad de la grava", 2400, 2900, "kg/m³",
                              "Agregados de peso normal suelen estar entre 2400 y 2900 kg/m³."),
    "sand_df": TypicalRange("Densidad de la arena", 2400, 2900, "kg/m³",
                            "Agregados de peso normal suelen estar entre 2400 y 2900 kg/m³."),
    "cement_density": TypicalRange("Densidad del cemento", 2850, 3200, "kg/m³",
                                   "El cemento Portland ronda 3150 kg/m³; los adicionados, 2900 a 3100."),
    "slump_cm": TypicalRange("Asentamiento", 2.5, 12.5, "cm",
                             "La tabla ACI cubre de 2.5 a 10 cm para la mayoría de estructuras."),
    "gravel_absorption": TypicalRange("Absorción de la grava", 0.2, 4.0, "%",
                                      "Absorciones altas indican agregado poroso; revisa el peso SSS."),
    "sand_absorption": TypicalRange("Absorción de la arena", 0.2, 5.0, "%",
                                    "Absorciones altas indican agregado poroso; revisa el peso SSS."),
    "gravel_moisture": TypicalRange("Humedad de la grava", 0.0, 6.0, "%",
                                    "Una humedad muy alta suele ser un error en el peso húmedo."),
    "sand_moisture": TypicalRange("Humedad de la arena", 0.0, 12.0, "%",
                                  "Una humedad muy alta suele ser un error en el peso húmedo."),
}

# Diferencia máxima admisible entre la masa inicial y la suma retenida (INV-E-213 / ASTM C136)
MAX_GRADATION_DIFFERENCE_PCT = 0.3


@dataclass(frozen=True)
class RangeWarning:
    field: str
    label: str
    value: float
    low: float
    high: float
    unit: str
    hint: str

    @property
    def message(self):
        return self.message_in("es")

    def message_in(self, lang="es"):
        """Mensaje del aviso en el idioma dado ("es" o "en")."""
        from .i18n import translate

        unit = f" {self.unit}" if self.unit else ""
        side = translate("bajo" if self.value < self.low else "alto", lang)
        template = translate("{label}: {value}{unit} es {side} para lo típico ({low} a {high}{unit}). {hint}", lang)
        return template.format(label=translate(self.label, lang), value=f"{self.value:,.4g}", unit=unit, side=side,
                               low=f"{self.low:,.4g}", high=f"{self.high:,.4g}", hint=translate(self.hint, lang))


def _check(field, value, warnings):
    r = TYPICAL_RANGES[field]
    if value is not None and not (r.low <= value <= r.high):
        warnings.append(RangeWarning(field, r.label, value, r.low, r.high, r.unit, r.hint))


def check_typical_ranges(values, gravel_sample=None, sand_sample=None):
    """Avisos por datos fuera de lo típico.

    values: {campo: valor} con cualquiera de las claves de ``TYPICAL_RANGES``.
        Los valores en cero o ausentes se ignoran (todavía no se han capturado).
    gravel_sample / sand_sample: ``LabSample`` opcionales para revisar humedad y absorción.
    """
    warnings = []
    for field in TYPICAL_RANGES:
        value = values.get(field)
        if value:   # 0 / None = sin capturar
            _check(field, float(value), warnings)

    for name, sample in (("gravel", gravel_sample), ("sand", sand_sample)):
        if sample is None or sample.dry_weight <= 0:
            continue
        if sample.sss_weight > 0:
            _check(f"{name}_absorption", calculate_absorption(sample.sss_weight, sample.dry_weight) * 100, warnings)
        if sample.wet_weight > 0:
            _check(f"{name}_moisture", calculate_moisture(sample.wet_weight, sample.dry_weight) * 100, warnings)
    return warnings


def gradation_difference_ok(difference_pct):
    """True si la diferencia de masa del tamizado está dentro de lo admisible (±0.3 %)."""
    return abs(difference_pct) <= MAX_GRADATION_DIFFERENCE_PCT
