# -*- coding: utf-8 -*-
"""
Created on Mon Dec 29 01:19:53 2025

@author: charl
"""

# -*- coding: utf-8 -*-
"""
Iterated Greedy (IG) para Unrelated Machines
Objetivo: minimizar SumWjTardiness
Stopping criterion: tiempo de cómputo (segundos)
"""

from copy import deepcopy
import random
from math import exp
import time

from ClaseUnrelatedMachinesSetup import UnrelatedMachinesSetup
from scheptk.util import sorted_index_asc

from funcionesM import (
    destruction_random,
    Construction_best_insertion,
    local_search_adjacent_swap
)

# --------------------------
# Configuración
# --------------------------
inst = UnrelatedMachinesSetup("instancia_30_trabajos_8.txt")

# Inputs del pseudocódigo: (T, δ)
T = 0.1
delta = 5

# Stopping criterion: tiempo de cómputo (segundos)
time_limit = 100.0  # <-- cámbialo a lo que uses (ej. 1, 10, 60, etc.)

# Semilla opcional para reproducibilidad
seed = 123
rng = random.Random(seed)

# --------------------------
# Solución inicial Π
# --------------------------
PI = sorted_index_asc(inst.dd)  # inicial (EDD)
obj = inst.SumWjTj(PI)

PI_b = deepcopy(PI)  # best
obj_b = obj

print("Initial PI =", PI)
print("Initial obj =", obj)

# --------------------------
# Bucle principal IG (por tiempo)
# --------------------------
start = time.perf_counter()
iters = 0
last_print = start

while (time.perf_counter() - start) < time_limit:
    iters += 1

    # Π' := Π
    PI_prime = deepcopy(PI)

    # --------------------------
    # Destruction
    # --------------------------
    PI_D, PI_R = destruction_random(PI_prime, delta, rng=rng)

    # --------------------------
    # Construction (best insertion)
    # --------------------------
    for job in PI_R:
        PI_D, _ = Construction_best_insertion(inst, PI_D, job, verbose=False)

    PI_prime = deepcopy(PI_D)
    obj_prime = inst.SumWjTj(PI_prime)

    # (Opcional) Intensificación: LS rápida
    obj_ls, PI_ls, improved = local_search_adjacent_swap(inst, PI_prime, verbose=False)
    if improved:
        PI_prime = deepcopy(PI_ls)
        obj_prime = obj_ls

    # --------------------------
    # Criterio de aceptación (SA-like)
    # --------------------------
    if obj_prime < obj:
        PI = deepcopy(PI_prime)
        obj = obj_prime

        if obj < obj_b:
            PI_b = deepcopy(PI)
            obj_b = obj

    else:
        # Δ respecto a la solución actual (SA estándar)
        delta_obj = obj_prime - obj

        p = exp(-(delta_obj) / T) if T > 0 else 0.0

        if rng.random() <= p:
            PI = deepcopy(PI_prime)
            obj = obj_prime

    # Logging cada ~0.5s (para no spamear)
    now = time.perf_counter()
    if (now - last_print) >= 0.5:
        elapsed = now - start
        print(f"t={elapsed:6.2f}s  iters={iters:6d}  current={obj:.4f}  best={obj_b:.4f}")
        last_print = now

# --------------------------
# Resultado final
# --------------------------
elapsed_total = time.perf_counter() - start
print("\nTime =", elapsed_total, "s")
print("Iterations =", iters)
print("Best PI =", PI_b)
print("Best obj =", obj_b)
