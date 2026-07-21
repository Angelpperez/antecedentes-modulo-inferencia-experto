"""
Valida los antecedentes del Anexo 4 asociados a operacion y resultados.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any


class LectorOperacion:
    def __init__(self, raiz_anexo: Path) -> None:
        self.raiz_anexo = raiz_anexo

    def leer_indicadores(self, ruta_relativa: str) -> dict[str, float]:
        ruta = self.raiz_anexo / ruta_relativa
        with ruta.open(encoding="utf-8", newline="") as archivo:
            lector = csv.DictReader(archivo)
            return {fila["indicador"]: float(fila["valor"]) for fila in lector}

    def leer_preferencias(self, ruta_relativa: str) -> list[dict[str, str]]:
        ruta = self.raiz_anexo / ruta_relativa
        with ruta.open(encoding="utf-8", newline="") as archivo:
            return list(csv.DictReader(archivo))


class ValidadorOperacion:
    def __init__(self, raiz_anexo: Path) -> None:
        self.lector = LectorOperacion(raiz_anexo)

    def construir_resumen(self) -> dict[str, Any]:
        tiempos = self.lector.leer_indicadores("datos/tiempos_redaccion_vs_generacion.csv")
        preferencias = self.lector.leer_preferencias("datos/preferencia_ciega_modelos.csv")
        return {
            "tiempo_medio_manual_segundos": tiempos["tiempo_medio_manual_segundos"],
            "tiempo_medio_modelo_segundos": tiempos["tiempo_medio_modelo_segundos"],
            "reduccion_media_porcentaje": tiempos["reduccion_media_porcentaje"],
            "n_estrategias_manual": int(tiempos["n_estrategias_manual"]),
            "n_generaciones_modelo": int(tiempos["n_generaciones_modelo"]),
            "preferencias": preferencias,
        }

    def ejecutar(self) -> None:
        print(json.dumps(self.construir_resumen(), ensure_ascii=False, indent=2))


def principal() -> None:
    raiz_anexo = Path(__file__).resolve().parents[1]
    ValidadorOperacion(raiz_anexo).ejecutar()


if __name__ == "__main__":
    principal()
