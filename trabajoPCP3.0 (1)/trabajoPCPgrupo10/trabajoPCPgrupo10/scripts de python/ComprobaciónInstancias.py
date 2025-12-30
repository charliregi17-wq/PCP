# -*- coding: utf-8 -*-
"""
Script de comprobación y comparación de reglas sobre una instancia.

- Carga una instancia de UnrelatedMachinesSetup.
- Ejecuta las reglas de despacho implementadas.
- Muestra secuencias y valores de la función objetivo.
- Imprime los completion times Cj de la(s) mejor(es) regla(s).
- Genera el diagrama de Gantt correspondiente.

Uso recomendado:
    python ComprobacionInstancias.py instancia_30_trabajos_1.txt

Si no se pasa argumento, usará por defecto 'instancia_30_trabajos_1.txt'
en la misma carpeta donde está este script.
"""

import os
import sys

from ClaseUnrelatedMachinesSetup import UnrelatedMachinesSetup
from Reglasdespacho_setup import (
    regla_EDD,
    regla_WSPT,
    regla_ATC,
    regla_compuesta,
    # Más adelante podréis añadir aquí regla_CR, regla_MSD, etc.
)


# ---------------------------------------------------------------------
# Selección de instancia de forma portable (sin rutas de tu ordenador)
# ---------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

if len(sys.argv) > 1:
    # nombre de fichero pasado por línea de comandos
    nombre_fichero_instancia = sys.argv[1]
else:
    # instancia por defecto (en la misma carpeta que este script)
    nombre_fichero_instancia = "instancia_30_trabajos_1.txt"

NOMBRE_INSTANCIA = os.path.join(BASE_DIR, nombre_fichero_instancia)


# ---------------------------------------------------------------------
# Función auxiliar para obtener Cj a partir de ct()
# ---------------------------------------------------------------------
def obtener_completion_times(inst, secuencia):
    """
    Devuelve una lista C_jobs donde C_jobs[j] es el completion time del trabajo j.

    Se apoya directamente en inst.ct(secuencia), que devuelve:
        - C_matrix: matriz de completion times (máquinas x posición en la secuencia)
        - order:    lista con los trabajos en el orden de la secuencia

    Para cada posición pos, el trabajo 'job = order[pos]' se ejecuta en una única
    máquina. Su Cj será el valor distinto de cero en la columna 'pos' de C_matrix.
    """
    C_matrix, order = inst.ct(secuencia)

    num_machines = inst.machines
    num_jobs = inst.jobs

    # Inicializamos Cj a 0
    C_jobs = [0] * num_jobs

    for pos, job in enumerate(order):
        # buscamos el completion time de este trabajo en la columna 'pos'
        Cj = 0
        for m in range(num_machines):
            if C_matrix[m][pos] != 0:
                Cj = C_matrix[m][pos]
                break
        C_jobs[job] = Cj

    return C_jobs


# ---------------------------------------------------------------------
# Programa principal
# ---------------------------------------------------------------------
def main():
    print(f"Usando instancia: {NOMBRE_INSTANCIA}")
    inst = UnrelatedMachinesSetup(NOMBRE_INSTANCIA)

    # Reglas de despacho (de momento las que ya tenéis)
    S_edd, obj_edd   = regla_EDD(inst)
    S_wspt, obj_wspt = regla_WSPT(inst)
    S_atc, obj_atc   = regla_ATC(inst)
    S_comp, obj_comp = regla_compuesta(inst)

    # Aquí será fácil añadir nuevas reglas simples (CR, MSD, etc.)
    resultados = {
        "EDD":   (S_edd, obj_edd),
        "WSPT":  (S_wspt, obj_wspt),
        "ATC":   (S_atc, obj_atc),
        "COMP":  (S_comp, obj_comp),
    }

    print('\nSecuencias y valores de la función objetivo (Σ wj·Lj, por ejemplo):')

    for nombre, (sec, obj) in resultados.items():
        print(f"{nombre:5s} -> Secuencia: {sec} | OBJ = {obj}")

    # Encontrar el mejor valor (mínimo)
    mejor_valor = min(obj for (_, obj) in resultados.values())
    mejores_reglas = [nom for nom, (_, obj) in resultados.items() if obj == mejor_valor]

    print("\n--- COMPARACIÓN GLOBAL ---")
    if len(mejores_reglas) == 1:
        print(f"La mejor regla es {mejores_reglas[0]}, con OBJ = {mejor_valor}")
    else:
        print(f"Empate entre: {mejores_reglas} con OBJ = {mejor_valor}")

    # Mostrar completion times y Gantt para las mejores secuencias
    for nombre in mejores_reglas:
        secuencia, _ = resultados[nombre]
        print(f"\nCompletion times Cj para la regla {nombre}:")

        C_jobs = obtener_completion_times(inst, secuencia)

        # Trabajos numerados de 1 a N al imprimir
        for j, Cj in enumerate(C_jobs, start=1):
            print(f"C{j} = {Cj}")

        print(f"\nDiagrama de Gantt para la regla {nombre}:")
        inst.print_schedule(secuencia)


if __name__ == "__main__":
    main()
