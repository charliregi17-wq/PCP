# -*- coding: utf-8 -*-
"""
Created on Mon Dec 29 01:20:40 2025

@author: charl
"""

# -*- coding: utf-8 -*-
"""
Simulated Annealing (SA) para UnrelatedMachinesSetup
Objetivo: minimizar SumWjTardiness
"""

from copy import deepcopy
import random
from math import exp

from scheptk.util import sorted_index_asc
from funcionesM import intercambiar

from ClaseUnrelatedMachinesSetup import UnrelatedMachinesSetup


# -------------------------
# Cargar instancia
# -------------------------
inst = UnrelatedMachinesSetup("instancia_30_trabajos_1.txt")  # cambia el nombre a tu fichero


# -------------------------
# Parámetros SA
# -------------------------
T_i = 100
T_min = 0.001
r = 0.5


# -------------------------
# Solución inicial
# -------------------------
pi_i = sorted_index_asc(inst.dd)              # EDD como inicial (puedes sustituirlo por tu secuencia buena)
pi_best = deepcopy(pi_i)
best_obj = inst.SumWjTj(pi_i)

pi_c = deepcopy(pi_best)
T = T_i

print("S=", pi_i)
print("Obj inicial=", best_obj)


# -------------------------
# Bucle SA
# -------------------------
while T > T_min:
    pi = deepcopy(pi_c)

    # Vecindario: adjacent swap (como tu ejemplo)
    for i in range(len(pi) - 1):
        vecino = intercambiar(pi, i, i + 1)
        obj = inst.SumWjTj(vecino)

        if obj < best_obj:
            pi_best = deepcopy(vecino)
            best_obj = obj
            pi_c = deepcopy(vecino)
        else:
            # Random uniforme en [0,1] (SA correcto)
            if random.random() <= exp(-(obj - best_obj) / T):
                pi_c = deepcopy(vecino)

    T = T * r


print("Best_sec=", pi_best, "Best_obj=", best_obj)
