from pathlib import Path
from src.loader import load_contracts
from src.validator import load_rules, validate_contracts
from src.reporter import generate_report, generate_clean_csv, print_console_summary


def main():
    """Función principal que orquesta todo el pipeline de validación."""
    
    # Definir rutas
    base_dir = Path(__file__).parent
    csv_path = base_dir / 'data' / 'contratos.csv'
    rules_path = base_dir / 'config' / 'reglas.yaml'
    report_path = base_dir / 'output' / 'reporte.json'
    clean_csv_path = base_dir / 'data' / 'contratos_limpios.csv'
    
    print("Iniciando pipeline de validación de contratos...\n")
    
    # Paso 1: Cargar el CSV
    print("Paso 1: Cargando contratos desde CSV...")
    df = load_contracts(str(csv_path))
    print(f"   OK: {len(df)} contratos cargados\n")
    
    # Paso 2: Cargar reglas de validación
    print("Paso 2: Cargando reglas de validación...")
    rules = load_rules(str(rules_path))
    print("   OK: Reglas cargadas\n")
    
    # Paso 3: Validar contratos
    print("Paso 3: Validando contratos...")
    validation_results = validate_contracts(df, rules)
    print("   OK: Validación completada\n")
    
    # Paso 4: Generar reporte JSON
    print("Paso 4: Generando reporte JSON...")
    generate_report(validation_results, str(report_path))
    print(f"   OK: Reporte guardado en {report_path}\n")
    
    # Paso 5: Generar CSV limpio
    print("Paso 5: Generando CSV con contratos válidos...")
    generate_clean_csv(df, validation_results, str(clean_csv_path))
    print(f"   OK: CSV limpio guardado en {clean_csv_path}\n")
    
    # Paso 6: Imprimir resumen en consola
    print("Paso 6: Resumen de validación:")
    print_console_summary(validation_results)
    
    print("\nPipeline completado exitosamente.")


if __name__ == '__main__':
    main()
