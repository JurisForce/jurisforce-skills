#!/usr/bin/env python3
"""Copia os módulos comuns da cópia-mestra (skills/escrita-mapear-estilo/scripts) para as outras skills.

Cada skill precisa funcionar instalada sozinha, então leva sua cópia. Rode depois de editar a mestra:
  python -I ferramentas/sincronizar_comum.py
O teste tests/test_sincronia.py falha se alguma cópia divergir.
"""
import os
import shutil

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MESTRA = os.path.join(RAIZ, "skills", "escrita-mapear-estilo", "scripts")
COPIAS = {
    "estilo_comum.py": ["escrita-aplicar-estilo", "escrita-revisor-anti-ia", "escrita-calibrar-estilo"],
    "metricas.py": ["escrita-aplicar-estilo"],
}

if __name__ == "__main__":
    for arquivo, skills in COPIAS.items():
        for s in skills:
            destino = os.path.join(RAIZ, "skills", s, "scripts")
            os.makedirs(destino, exist_ok=True)
            shutil.copyfile(os.path.join(MESTRA, arquivo), os.path.join(destino, arquivo))
            print(f"{arquivo} -> {s}")
