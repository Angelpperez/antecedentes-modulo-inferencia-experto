"""
Valida los antecedentes del Anexo 3 asociados a operacion y resultados.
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

    def contar_filas(self, ruta_relativa: str) -> int:
        ruta = self.raiz_anexo / ruta_relativa
        with ruta.open(encoding="utf-8", newline="") as archivo:
            return sum(1 for _ in csv.DictReader(archivo))


class ValidadorOperacion:
    def __init__(self, raiz_anexo: Path) -> None:
        self.lector = LectorOperacion(raiz_anexo)

    def construir_resumen(self) -> dict[str, Any]:
        tiempos = self.lector.leer_indicadores("datos/tiempos_redaccion_vs_generacion.csv")
        diseno = self.lector.leer_indicadores("datos/resumen_diseno_votacion_ciega.csv")
        preferencias = self.lector.leer_preferencias("datos/resumen_preferencia_modelo_vs_estrategia_real.csv")
        resultado_modelos = self.lector.leer_preferencias("datos/resumen_resultado_por_tipo_modelo.csv")
        return {
            "tiempo_medio_manual_segundos": tiempos["tiempo_medio_manual_segundos"],
            "tiempo_medio_modelo_segundos": tiempos["tiempo_medio_modelo_segundos"],
            "reduccion_media_porcentaje": tiempos["reduccion_media_porcentaje"],
            "n_estrategias_manual": int(tiempos["n_estrategias_manual"]),
            "n_generaciones_modelo": int(tiempos["n_generaciones_modelo"]),
            "votos_validos": int(diseno["votos_validos"]),
            "evaluadores_anonimos": int(diseno["evaluadores_anonimos"]),
            "casos_eval_anonimos": int(diseno["casos_eval_anonimos"]),
            "filas_votos_anonimizados": self.lector.contar_filas("datos/votos_preferencia_ciega_anonimizados.csv"),
            "filas_rubrica_anonimizada": self.lector.contar_filas("datos/rubrica_preferencia_ciega_anonimizada.csv"),
            "preferencias": preferencias,
            "resultado_por_tipo_modelo": resultado_modelos,
        }

    def ejecutar(self) -> None:
        print(json.dumps(self.construir_resumen(), ensure_ascii=False, indent=2))


def principal() -> None:
    raiz_anexo = Path(__file__).resolve().parents[1]
    ValidadorOperacion(raiz_anexo).ejecutar()


if __name__ == "__main__":
    principal()
