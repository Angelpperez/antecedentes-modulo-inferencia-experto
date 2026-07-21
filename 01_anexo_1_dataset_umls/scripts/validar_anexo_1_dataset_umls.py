"""
Valida los antecedentes del Anexo 1 asociados a dataset, UMLS y grafo MIE.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any


class LectorEvidencia:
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


class ValidadorDatasetUMLS:
    def __init__(self, raiz_anexo: Path) -> None:
        self.lector = LectorEvidencia(raiz_anexo)

    def construir_resumen(self) -> dict[str, Any]:
        cobertura = self.lector.leer_json("resultados/resumen_cobertura_auditoria_umls.json")
        return {
            "ejemplos_base": self.lector.contar_jsonl("datos/base_conocimiento_ejemplos_156_saneada.jsonl"),
            "casos_canonicos": len(self.lector.leer_json("datos/casos_canonicos_60_saneados.json")),
            "embeddings_casos": self.lector.contar_jsonl("datos/embeddings_ontologicos_casos.jsonl"),
            "nodos_grafo_semantico": self.lector.contar_csv("datos/grafo_semantico_nodos.csv"),
            "aristas_grafo_semantico": self.lector.contar_csv("datos/grafo_semantico_aristas.csv"),
            "nodos_grafo_operativo": self.lector.contar_csv("datos/grafo_operativo_nodos.csv"),
            "aristas_grafo_operativo": self.lector.contar_csv("datos/grafo_operativo_aristas.csv"),
            "cobertura_umls": cobertura.get("cobertura", {}),
        }

    def ejecutar(self) -> None:
        print(json.dumps(self.construir_resumen(), ensure_ascii=False, indent=2))


def principal() -> None:
    raiz_anexo = Path(__file__).resolve().parents[1]
    ValidadorDatasetUMLS(raiz_anexo).ejecutar()


if __name__ == "__main__":
    principal()
