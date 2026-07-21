"""
Valida los antecedentes del Anexo 3 asociados a particiones y entrenamiento.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any


class LectorEntrenamiento:
    def __init__(self, raiz_anexo: Path) -> None:
        self.raiz_anexo = raiz_anexo

    def contar_jsonl(self, ruta_relativa: str) -> int:
        ruta = self.raiz_anexo / ruta_relativa
        with ruta.open(encoding="utf-8") as archivo:
            return sum(1 for linea in archivo if linea.strip())

    def contar_csv(self, ruta_relativa: str) -> int:
        ruta = self.raiz_anexo / ruta_relativa
        with ruta.open(encoding="utf-8", newline="") as archivo:
            return max(sum(1 for _ in csv.reader(archivo)) - 1, 0)

    def leer_json(self, ruta_relativa: str) -> Any:
        ruta = self.raiz_anexo / ruta_relativa
        return json.loads(ruta.read_text(encoding="utf-8"))


class ValidadorEntrenamiento:
    letras = ["a", "b", "c", "d", "e"]

    def __init__(self, raiz_anexo: Path) -> None:
        self.lector = LectorEntrenamiento(raiz_anexo)

    def resumen_folds(self) -> list[dict[str, int | str]]:
        filas = []
        for letra in self.letras:
            entrenamiento = self.lector.contar_jsonl(f"datos/kfold/fold_{letra}_train_saneado.jsonl")
            validacion = self.lector.contar_jsonl(f"datos/kfold/fold_{letra}_validation_saneado.jsonl")
            filas.append(
                {
                    "fold": letra,
                    "entrenamiento": entrenamiento,
                    "validacion": validacion,
                    "total_desarrollo": entrenamiento + validacion,
                }
            )
        return filas

    def construir_resumen(self) -> dict[str, Any]:
        metricas = self.lector.leer_json("metricas/evaluacion/metricas_comparativas_retencion.json")
        return {
            "dataset_desarrollo": self.lector.contar_jsonl("datos/final/dataset_entrenamiento_desarrollo_144_saneado.jsonl"),
            "dataset_completo_posterior": self.lector.contar_jsonl("datos/final/dataset_completo_posterior_156_saneado.jsonl"),
            "retencion_externa": self.lector.contar_jsonl("datos/retencion/conjunto_retencion_externa_12_saneado.jsonl"),
            "folds": self.resumen_folds(),
            "metricas_por_modelo": metricas.get("modelos", {}),
            "comparacion_pareada": metricas.get("comparacion_pareada", {}),
            "filas_metricas_openai": {
                ruta.name: self.lector.contar_csv(str(ruta.relative_to(self.lector.raiz_anexo)))
                for ruta in sorted((self.lector.raiz_anexo / "metricas/openai").glob("metricas_pasos_*.csv"))
            },
        }

    def ejecutar(self) -> None:
        print(json.dumps(self.construir_resumen(), ensure_ascii=False, indent=2))


def principal() -> None:
    raiz_anexo = Path(__file__).resolve().parents[1]
    ValidadorEntrenamiento(raiz_anexo).ejecutar()


if __name__ == "__main__":
    principal()
