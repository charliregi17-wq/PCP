from ClaseUnrelatedMachinesSetup import UnrelatedMachinesSetup
from HC1 import regla_ATC_dinamico, cheapest_insertion_rm, heuristic_sst_parallel

# =============================================================================
# 1. CARGA DE INSTANCIA
# =============================================================================

instancia = UnrelatedMachinesSetup("instancia_30_trabajos_8.txt")

# Lista para guardar los resultados: (Nombre, Secuencia, Objetivo)
resultados = []

# =============================================================================
# 2. EJECUCIÓN DE HEURÍSTICAS
# =============================================================================

# --- A. ATC Dinámico ---
print("\nEjecutando ATC Dinámico...")
seq_atc, obj_atc = regla_ATC_dinamico(instancia)
resultados.append(("ATC Dinámico", seq_atc, obj_atc))

# --- B. SST (Shortest Setup Time) ---
print("Ejecutando SST...")
seq_sst, obj_sst = heuristic_sst_parallel(instancia)
resultados.append(("SST (Shortest Setup Time)", seq_sst, obj_sst))

# --- C. Cheapest Insertion ---
print("Ejecutando Cheapest Insertion...")
seq_ci, obj_ci = cheapest_insertion_rm(instancia, initial_order=None)
resultados.append(("Cheapest Insertion", seq_ci, obj_ci))

# =============================================================================
# 3. REPORTE Y SELECCIÓN DE LA MEJOR (SECUENCIA_OPTIMA)
# =============================================================================
print(f"\n{'='*60}")
print(" REPORTE DETALLADO DE RESULTADOS")
print(f"{'='*60}")

mejor_objetivo = float('inf')
mejor_heuristica = ""

# Aquí inicializamos la variable  
secuencia_optima = [] 

for nombre, secuencia, objetivo in resultados:
    print(f"\n---> HEURÍSTICA: {nombre}")
    print(f"     Función Objetivo (Weighted Tardiness): {objetivo}")
    print("     Secuencia generada:")
    
    for m_idx, maq_seq in enumerate(secuencia):
        print(f"        Máquina {m_idx}: {maq_seq}")

    # Lógica para encontrar el mejor y guardar en secuencia_optima
    if objetivo < mejor_objetivo:
        mejor_objetivo = objetivo
        mejor_heuristica = nombre
        
        # AQUÍ SE GUARDA LA MEJOR SECUENCIA EN LA VARIABLE 
        secuencia_optima = secuencia
        
    elif objetivo == mejor_objetivo:
        pass

# =============================================================================
# 4. GANADOR Y VERIFICACIÓN
# =============================================================================
print(f"\n{'='*60}")
print(f" LA MEJOR HEURÍSTICA ES: {mejor_heuristica}")
print(f"{'='*60}")
print(f" Con un objetivo de: {mejor_objetivo}")

print("\n VERIFICACIÓN DE LA VARIABLE 'secuencia_optima':")
print(secuencia_optima)



import json



# =============================================================================
# 5. GUARDAR PARA EL OTRO SCRIPT
# =============================================================================
nombre_archivo = "secuencia_ganadora.json"

# Guardamos solo la lista de la secuencia
with open(nombre_archivo, "w") as archivo:
    json.dump(secuencia_optima, archivo)

print(f"\n[LISTO] La secuencia óptima se ha guardado en '{nombre_archivo}'.")
