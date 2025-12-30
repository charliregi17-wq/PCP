# -*- coding: utf-8 -*-
"""
Created on Mon Dec 29 01:18:27 2025

@author: charl
"""""

from copy import deepcopy


def intercambiar(sec, pos1, pos2):
    sec_resultante = deepcopy(sec)
    sec_resultante[pos1] = sec[pos2]
    sec_resultante[pos2] = sec[pos1]
    return sec_resultante


def insertar(sec, pos1, pos2):
    sec_resultante = deepcopy(sec)
    j0 = sec_resultante[pos1]
    sec_resultante.remove(j0)
    sec_resultante.insert(pos2, j0)
    return sec_resultante


from math import inf
import random


def Construction_best_insertion(inst, sec_parcial, job, verbose=False):
    """
    Inserta 'job' en la mejor posición posible dentro de 'sec_parcial'
    minimizando SumWjTardiness.
    Devuelve: (mejor_seq, mejor_obj)
    """
    best_obj = inf
    best_seq = None

    for i in range(len(sec_parcial) + 1):
        seq_aux = deepcopy(sec_parcial)
        seq_aux.insert(i, job)
        obj = inst.SumWjTj(seq_aux)

        if verbose:
            print("  try:", seq_aux, "obj=", obj)

        if obj < best_obj:
            best_obj = obj
            best_seq = seq_aux

    return best_seq, best_obj


def destruction_random(PI, delta, rng=None):
    """
    Destrucción IG:
    - Selecciona 'delta' jobs aleatorios de PI (sin reemplazo)
    - Devuelve (PI_D, PI_R)
      PI_D: secuencia restante (después de eliminar esos jobs)
      PI_R: lista de jobs eliminados (en el orden en que se seleccionaron)
    """
    if rng is None:
        rng = random

    PI_D = deepcopy(PI)
    PI_R = []

    # delta no puede superar n-1 (o n) según quieras permitir secuencia vacía
    d = min(delta, len(PI_D))

    for _ in range(d):
        j = rng.choice(PI_D)     # job aleatorio de PI_D
        PI_D.remove(j)           # remove job
        PI_R.append(j)           # lo metes en el conjunto removido

    return PI_D, PI_R


def local_search_adjacent_swap(inst, PI, verbose=False):
    """
    (Opcional pero útil en IG): una LS simple por swaps adyacentes.
    Recorre una vez el vecindario de swaps adyacentes y devuelve la mejor mejora.
    Devuelve: (obj_mejor, PI_mejor, improved)
    """
    best_PI = deepcopy(PI)
    best_obj = inst.SumWjTj(best_PI)
    improved = False

    for i in range(len(PI) - 1):
        vecino = intercambiar(PI, i, i + 1)
        obj = inst.SumWjTj(vecino)

        if verbose:
            print("  LS vecino=", vecino, "obj=", obj)

        if obj < best_obj:
            best_obj = obj
            best_PI = deepcopy(vecino)
            improved = True

    return best_obj, best_PI, improved
