import pandas as pd
from pathlib import Path


def load_contracts(csv_path: str) -> pd.DataFrame:
    """
    Carga el CSV de contratos usando pandas.
    
    Args:
        csv_path: Ruta al archivo CSV de contratos.
        
    Returns:
        DataFrame con los datos de los contratos.
    """
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"El archivo {csv_path} no existe.")
    
    df = pd.read_csv(csv_path, dtype=str)
    return df
