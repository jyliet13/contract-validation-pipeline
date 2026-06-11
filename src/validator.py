import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

import yaml


def load_rules(yaml_path: str) -> Dict[str, Any]:
    """
    Carga las reglas de validación desde el archivo YAML.

    Args:
        yaml_path: Ruta al archivo YAML de reglas.

    Returns:
        Diccionario con las reglas de validación.
    """
    path = Path(yaml_path)
    if not path.exists():
        raise FileNotFoundError(f"El archivo {yaml_path} no existe.")

    with open(yaml_path, "r", encoding="utf-8") as f:
        rules = yaml.safe_load(f)

    return rules or {}


def _is_blank(value: Any) -> bool:
    """Devuelve True si el valor está vacío o es NaN."""
    if value is None:
        return True
    if isinstance(value, float) and value != value:
        return True
    return str(value).strip() == ""


def _parse_date(value: Any, date_format: str) -> datetime:
    """Convierte una fecha de texto a datetime usando el formato del YAML."""
    python_format = {
        "DD/MM/YYYY": "%d/%m/%Y",
        "YYYY-MM-DD": "%Y-%m-%d",
    }.get(date_format, date_format)
    return datetime.strptime(str(value).strip(), python_format)


def _append_error(errors: List[Dict[str, str]], field: str, value: Any, message: str) -> None:
    errors.append(
        {
            "campo": field,
            "valor_actual": value,
            "motivo": message,
        }
    )


def validate_row(row: Dict[str, Any], rules: Dict[str, Any]) -> List[Dict[str, str]]:
    """
    Valida una fila de contrato contra las reglas definidas.

    Args:
        row: Diccionario con los datos del contrato.
        rules: Diccionario con las reglas de validación.

    Returns:
        Lista de errores encontrados. Cada error es un diccionario con:
        - campo: nombre del campo
        - valor_actual: valor que falló la validación
        - motivo: descripción del error
    """
    errors: List[Dict[str, str]] = []

    for field, rule in rules.items():
        value = row.get(field)
        message = rule.get("mensaje_error", "Valor inválido")
        is_required = rule.get("required", False)

        if _is_blank(value):
            if is_required:
                _append_error(errors, field, value, message)
            continue

        if "regex" in rule:
            if not re.match(rule["regex"], str(value).strip()):
                _append_error(errors, field, value, message)
                continue

        if "min_longitud" in rule:
            if len(str(value).strip()) < int(rule["min_longitud"]):
                _append_error(errors, field, value, message)
                continue

        if "minimo" in rule or "maximo" in rule:
            try:
                numeric_value = float(str(value).replace(",", "."))
            except (TypeError, ValueError):
                _append_error(errors, field, value, message)
                continue

            minimum = rule.get("minimo")
            maximum = rule.get("maximo")

            if minimum is not None and numeric_value <= float(minimum):
                _append_error(errors, field, value, message)
                continue

            if maximum is not None and numeric_value >= float(maximum):
                _append_error(errors, field, value, message)
                continue

        if "formato" in rule:
            try:
                _parse_date(value, rule["formato"])
            except ValueError:
                _append_error(errors, field, value, message)
                continue

        if "posterior_a" in rule:
            previous_field = rule["posterior_a"]
            previous_rule = rules.get(previous_field, {})
            previous_value = row.get(previous_field)

            if _is_blank(previous_value):
                continue

            try:
                current_date = _parse_date(value, rule.get("formato", "DD/MM/YYYY"))
                previous_date = _parse_date(previous_value, previous_rule.get("formato", "DD/MM/YYYY"))
            except ValueError:
                continue

            if current_date <= previous_date:
                _append_error(errors, field, f"{previous_value} - {value}", message)

    return errors


def validate_contracts(df, rules: Dict[str, Any]) -> Dict[str, List[Dict[str, Any]]]:
    """
    Valida todos los contratos del DataFrame.

    Args:
        df: DataFrame de pandas con los contratos.
        rules: Diccionario con las reglas de validación.

    Returns:
        Diccionario donde la clave es el id_contrato y el valor es la lista de errores.
    """
    results = {}

    for _, row in df.iterrows():
        id_contrato = row["id_contrato"]
        row_dict = row.to_dict()
        errors = validate_row(row_dict, rules)
        results[id_contrato] = errors

    return results
