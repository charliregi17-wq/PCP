# -*- coding: utf-8 -*-
"""
Reglas de despacho y reglas compuestas para el caso práctico
UnrelatedMachines con setup.

Se incluyen:

REGLAS SIMPLES DE DESPACHO:
    - EDD  (Earliest Due Date)
    - WSPT (Weighted Shortest Processing Time, usando p_j promedio)
    - CR   (Critical Ratio)
    - MSD  (Minimum Slack)

REGLAS COMPUESTAS:
    - ATC  (Apparent Tardiness Cost)
    - Regla compuesta propia (α·WSPT + β·urgencia)

Todas las funciones reciben:
    inst: objeto de tipo UnrelatedMachinesSetup (hereda de Model)

y devuelven:
    sequence: lista de índices de trabajo (0..jobs-1)
    objective: valor de la función objetivo inst.SumWjLj(sequence)
"""


from scheptk.util import sorted_index_asc, sorted_index_desc
import math


# --------------------------------------------------------
# Funciones auxiliares
# --------------------------------------------------------
def pt_avg_list(inst):
    """
    Devuelve una lista con el tiempo de proceso medio de cada trabajo j
    a lo largo de las máquinas.

    p̄_j = (1/m) * sum_{i=0..m-1} pt[i][j]
    """
    I, J = inst.machines, inst.jobs
    return [sum(inst.pt[i][j] for i in range(I)) / I for j in range(J)]


# --------------------------------------------------------
# REGLAS SIMPLES DE DESPACHO
# --------------------------------------------------------
def regla_EDD(inst):
    """
    Regla EDD (Earliest Due Date):
    Ordena los trabajos por fecha de entrega ascendente (due date más temprana).

    sequence = sorted_index_asc(inst.dd)
    """
    sequence = sorted_index_asc(inst.dd)
    objective = inst.SumWjLj(sequence)
    return sequence, objective


def regla_WSPT(inst):
    """
    Regla de despacho WSPT (Weighted Shortest Processing Time):

    Prioridad basada en:
        w_j / p̄_j

    donde p̄_j es el tiempo de proceso medio del trabajo j
    en las distintas máquinas.

    Se ordena de mayor a menor ratio w_j / p̄_j.
    """
    pt_avg = pt_avg_list(inst)

    # Ratio WSPT = w_j / pt_avg_j
    ratios = [
        inst.w[j] / pt_avg[j] if pt_avg[j] > 0 else 0.0
        for j in range(inst.jobs)
    ]

    # Orden descendente de ratios
    sequence = sorted_index_desc(ratios)
    objective = inst.SumWjLj(sequence)
    return sequence, objective


def regla_CR(inst, t=0):
    """
    Regla CR (Critical Ratio):

    CR_j = (d_j - t) / p̄_j

    - d_j: due date del trabajo j
    - t: tiempo actual (aquí t=0 para secuenciación inicial)
    - p̄_j: tiempo de proceso medio del trabajo j

    Se priorizan los trabajos con CR más pequeño (más "críticos"),
    por lo que se ordena CR_j en orden ascendente.
    """
    pt_avg = pt_avg_list(inst)
    CR_values = []
    for j in range(inst.jobs):
        if pt_avg[j] > 0:
            CR = (inst.dd[j] - t) / pt_avg[j]
        else:
            # Si el tiempo medio fuera 0 (caso patológico), damos un CR grande
            CR = float('inf')
        CR_values.append(CR)

    sequence = sorted_index_asc(CR_values)
    objective = inst.SumWjLj(sequence)
    return sequence, objective


def regla_MSD(inst, t=0):
    """
    Regla MSD (Minimum Slack, también llamada MSLK):

    slack_j = d_j - t - p̄_j

    - d_j: due date del trabajo j
    - t: tiempo actual (0 en secuenciación inicial)
    - p̄_j: tiempo de proceso medio del trabajo j

    Se priorizan los trabajos con menor slack (menos margen),
    por lo que se ordena slack_j en orden ascendente.
    """
    pt_avg = pt_avg_list(inst)

    slack_values = [
        (inst.dd[j] - t - pt_avg[j]) for j in range(inst.jobs)
    ]

    sequence = sorted_index_asc(slack_values)
    objective = inst.SumWjLj(sequence)
    return sequence, objective


# --------------------------------------------------------
# REGLAS COMPUESTAS (COMPOSITE RULES)
# --------------------------------------------------------
def regla_ATC(inst, t=0, k=3.0):
    """
    Regla ATC (Apparent Tardiness Cost) - composite rule:

    Prioridad aproximada:
        ATC_j = (w_j / p̄_j) * exp( - max(0, d_j - p̄_j - t) / (k * p_bar) )

    donde:
        p̄_j : tiempo medio de proceso del trabajo j
        p_bar: promedio de los p̄_j (para normalizar)
        k    : parámetro que controla la "agresividad" de la urgencia

    Se ordena la prioridad ATC_j en orden descendente.
    """
    pt_avg = pt_avg_list(inst)
    p_bar = sum(pt_avg) / len(pt_avg) if len(pt_avg) > 0 else 1.0

    ratios = []
    for j in range(inst.jobs):
        if pt_avg[j] <= 0:
            priority = 0.0
        else:
            w_over_p = inst.w[j] / pt_avg[j]
            slack = max(0.0, inst.dd[j] - pt_avg[j] - t)
            priority = w_over_p * math.exp(- slack / (k * p_bar))
        ratios.append(priority)

    sequence = sorted_index_desc(ratios)
    objective = inst.SumWjLj(sequence)
    return sequence, objective


def regla_compuesta(inst, alpha=1.0, beta=1.0, t=0):
    """
    Regla compuesta propia (composite rule):

    Combina:
        - Componente tipo WSPT: w_j / p̄_j
        - Componente de urgencia en función del slack:

            slack_j = d_j - t - p̄_j
            urgencia_j = 1 / (1 + slack_j)   (mayor si slack_j es pequeño)

    Prioridad:
        priority_j = alpha * (w_j / p̄_j) + beta * urgencia_j

    Se ordena la prioridad en orden descendente.
    """
    pt_avg = pt_avg_list(inst)

    urgencias = []
    ratios_w_over_p = []

    for j in range(inst.jobs):
        # slack basado en p̄_j
        slack = max(0.0, inst.dd[j] - pt_avg[j] - t)
        urg = 1.0 / (1.0 + slack)
        urgencias.append(urg)

        if pt_avg[j] > 0:
            ratio = inst.w[j] / pt_avg[j]
        else:
            ratio = 0.0
        ratios_w_over_p.append(ratio)

    priority = [
        alpha * ratios_w_over_p[j] + beta * urgencias[j]
        for j in range(inst.jobs)
    ]

    sequence = sorted_index_desc(priority)
    objective = inst.SumWjLj(sequence)
    return sequence, objective
