# -*- coding: utf-8 -*-
import math
import numpy as np
import copy

def regla_ATC_dinamico(inst, k=3.0):
    U = set(range(inst.jobs))
    sequence = [[] for _ in range(inst.machines)]
    machine_times = np.zeros(inst.machines)
    
    avg_pt_per_job = []
    for j in range(inst.jobs):
        avg = sum(inst.pt[m][j] for m in range(inst.machines)) / inst.machines
        avg_pt_per_job.append(avg)

    while U:
        m_idx = np.argmin(machine_times)
        t_now = machine_times[m_idx]
        
        if len(U) > 0:
            p_bar = sum(avg_pt_per_job[j] for j in U) / len(U)
        else:
            p_bar = 1.0

        best_job = -1
        max_index = -1.0
        
        for j in U:
            p_ij = inst.pt[m_idx][j]
            d_j = inst.dd[j]
            w_j = inst.w[j]
            slack = max(d_j - p_ij - t_now, 0)
            
            if p_ij == 0:
                index = float('inf')
            else:
                exponent = -slack / (k * p_bar)
                index = (w_j / p_ij) * math.exp(exponent)
            
            if index > max_index:
                max_index = index
                best_job = j
        
        if best_job != -1:
            if len(sequence[m_idx]) > 0:
                last_job = sequence[m_idx][-1]
                setup_time = inst.S[last_job][best_job]
            else:
                setup_time = 0 
            
            sequence[m_idx].append(best_job)
            r_j = inst.r[best_job] if hasattr(inst, 'r') else 0
            start = max(t_now, r_j)
            machine_times[m_idx] = start + setup_time + inst.pt[m_idx][best_job]
            U.remove(best_job)
            
    
    objective = inst.SumWjLj(sequence)
    return sequence, objective


def heuristic_sst_parallel(inst):
    U = set(range(inst.jobs))
    sequence = [[] for _ in range(inst.machines)]
    machine_times = np.zeros(inst.machines)
    
    while U:
        m_idx = np.argmin(machine_times)
        t_now = machine_times[m_idx]
        best_job = -1
        min_cost = float('inf')
        last_job = sequence[m_idx][-1] if sequence[m_idx] else None
        
        for j in U:
            p_val = inst.pt[m_idx][j]
            if last_job is None:
                s_val = 0 
            else:
                s_val = inst.S[last_job][j]
            
            total_val = s_val + p_val
            if total_val < min_cost:
                min_cost = total_val
                best_job = j
                
        if best_job != -1:
            if last_job is None:
                setup_real = 0
            else:
                setup_real = inst.S[last_job][best_job]
            sequence[m_idx].append(best_job)
            r_j = inst.r[best_job] if hasattr(inst, 'r') else 0
            start = max(t_now, r_j)
            machine_times[m_idx] = start + setup_real + inst.pt[m_idx][best_job]
            U.remove(best_job)
            
    objective = inst.SumWjLj(sequence)
    return sequence, objective


def cheapest_insertion_rm(inst, initial_order=None):
    if initial_order is None:
        initial_order = list(range(inst.jobs))
        
    sequence = [[] for _ in range(inst.machines)]
    
    for job in initial_order:
        best_obj = float('inf')
        best_machine = -1
        best_pos = -1
        
        for m in range(inst.machines):
            for pos in range(len(sequence[m]) + 1):
                temp_seq = copy.deepcopy(sequence)
                temp_seq[m].insert(pos, job)
                
                # AHORA ESTO FUNCIONARÁ
                obj_val = inst.SumWjLj(temp_seq)
                
                if obj_val <= best_obj:
                    best_obj = obj_val
                    best_machine = m
                    best_pos = pos
        
        if best_machine != -1:
            sequence[best_machine].insert(best_pos, job)
            
    objective = inst.SumWjLj(sequence)
    return sequence, objective