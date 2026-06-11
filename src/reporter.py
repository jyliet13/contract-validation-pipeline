import json
import pandas as pd
from pathlib import Path
from typing import Dict, List, Any


def generate_report(validation_results: Dict[str, List[Dict[str, Any]]], output_path: str) -> None:
    """
    Genera el reporte JSON con los errores encontrados.
    
    Args:
        validation_results: Diccionario con id_contrato como clave y lista de errores como valor.
        output_path: Ruta donde se guardará el reporte JSON.
    """
    total_contratos = len(validation_results)
    contratos_validos = sum(1 for errors in validation_results.values() if len(errors) == 0)
    contratos_con_errores = total_contratos - contratos_validos
    total_errores = sum(len(errors) for errors in validation_results.values())
    
    errores_por_contrato = []
    for id_contrato, errors in validation_results.items():
        if errors:
            errores_por_contrato.append({
                'id_contrato': id_contrato,
                'errores': errors
            })
    
    report = {
        'resumen': {
            'total_contratos': total_contratos,
            'contratos_validos': contratos_validos,
            'contratos_con_errores': contratos_con_errores,
            'total_errores': total_errores
        },
        'errores_por_contrato': errores_por_contrato
    }
    
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)


def generate_clean_csv(df: pd.DataFrame, validation_results: Dict[str, List[Dict[str, Any]]], output_path: str) -> None:
    """
    Genera un CSV con solo las filas válidas (sin errores).
    
    Args:
        df: DataFrame original con todos los contratos.
        validation_results: Diccionario con id_contrato como clave y lista de errores como valor.
        output_path: Ruta donde se guardará el CSV limpio.
    """
    valid_ids = [id_contrato for id_contrato, errors in validation_results.items() if len(errors) == 0]
    clean_df = df[df['id_contrato'].isin(valid_ids)]
    
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    clean_df.to_csv(output_file, index=False)


def print_console_summary(validation_results: Dict[str, List[Dict[str, Any]]]) -> None:
    """
    Imprime en consola un resumen con colores usando colorama.
    
    Args:
        validation_results: Diccionario con id_contrato como clave y lista de errores como valor.
    """
    from colorama import Fore, Style, init
    
    init()
    
    for id_contrato, errors in validation_results.items():
        if len(errors) == 0:
            print(f"{Fore.GREEN}[OK] Contrato {id_contrato} valido{Style.RESET_ALL}")
        else:
            print(f"{Fore.RED}[ERR] Contrato {id_contrato} - {len(errors)} error(es) encontrado(s){Style.RESET_ALL}")
    
    total_contratos = len(validation_results)
    contratos_validos = sum(1 for errors in validation_results.values() if len(errors) == 0)
    contratos_con_errores = total_contratos - contratos_validos
    total_errores = sum(len(errors) for errors in validation_results.values())
    
    print(f"\n{Fore.CYAN}{'='*50}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}RESUMEN{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'='*50}{Style.RESET_ALL}")
    print(f"Total contratos: {total_contratos}")
    print(f"{Fore.GREEN}Contratos válidos: {contratos_validos}{Style.RESET_ALL}")
    print(f"{Fore.RED}Contratos con errores: {contratos_con_errores}{Style.RESET_ALL}")
    print(f"{Fore.RED}Total errores: {total_errores}{Style.RESET_ALL}")
