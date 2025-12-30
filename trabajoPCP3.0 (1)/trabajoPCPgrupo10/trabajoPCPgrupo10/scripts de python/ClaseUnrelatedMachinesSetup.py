import sys
from scheptk.util import read_tag, print_tag, random_sequence, find_index_min
from scheptk.scheptk import Model, NAP, Schedule, Task


class UnrelatedMachinesSetup(Model):
    def __init__(self, filename):

        # inicializamos nº de máquinas
        self.machines = 0

        print("----- Reading UnrelatedMachinesSetup instance data from file " + filename + " -------")

        self.jobs = read_tag(filename, "JOBS")
        if self.jobs == -1:
            print("No jobs specified. The program cannot continue.")
            sys.exit()
        else:
            print_tag("JOBS", self.jobs)

        self.machines = read_tag(filename, "MACHINES")
        if self.machines == -1:
            print("No machines specified. The program cannot continue.")
            sys.exit()
        else:
            print_tag("MACHINES", self.machines)

        self.pt = read_tag(filename, "PT")
        if self.pt == -1:
            print("No processing times specified. The program cannot continue.")
            sys.exit()
        else:
            if len(self.pt) != self.machines:
                print("Number of processing times does not match the number of machines (MACHINES={}, length of PT={}). The program cannot continue".format(self.machines, len(self.pt)))
                sys.exit()
            else:
                for i in range(self.machines):
                    if len(self.pt[i]) != self.jobs:
                        print("Number of processing times does not match the number of jobs for machine {} (JOBS={}, length of col={}). The program cannot continue".format(i, self.jobs, len(self.pt[i])))
                        sys.exit()
                print_tag("PT", self.pt)

        # S (setup times)
        self.S = read_tag(filename, "S")
        if self.S == -1:
            print("No setup times specified. The program cannot continue.")
            sys.exit()
        else:
            # Comprobación de dimensiones
            if len(self.S) != self.jobs:
                print("Number of rows in S does not match JOBS (JOBS={}, rows in S={}). The program cannot continue".format(self.jobs, len(self.S)))
                sys.exit()
            for j in range(self.jobs):
                if len(self.S[j]) != self.jobs:
                    print("Row {} of S does not have {} elements. The program cannot continue".format(j, self.jobs))
                    sys.exit()
            print_tag("S", self.S)

        # pesos, fechas de entrega y de liberación
        self.check_weights(filename)
        self.check_duedates(filename)
        self.check_releasedates(filename)

        print("----- end of UnrelatedMachinesSetup instance data from file " + filename + " -------")

    def ct(self, sequence):
        """
        Asigna los trabajos de 'sequence' a las máquinas siguiendo la regla ECT
        (Earliest Completion Time), pero teniendo en cuenta el setup:

        nuevo_ct = max(ct_machines[i], r[j]) + setup(prev_job, j) + p_ij
        """

        # ct acumulado de cada máquina
        ct_machines = [0 for _ in range(self.machines)]
        # último trabajo procesado en cada máquina (para el setup)
        last_job_machine = [-1 for _ in range(self.machines)]

        # matriz de completion times por máquina y posición en la secuencia
        ct = [[0 for _ in range(len(sequence))] for _ in range(self.machines)]

        for pos, job in enumerate(sequence):

            # para cada máquina calculamos a cuánto acabaría si asignamos este job ahí
            tentative_ct = []
            for i in range(self.machines):
                # setup según el último trabajo hecho en esa máquina
                prev_job = last_job_machine[i]
                if prev_job == -1:
                    setup_time = 0   # sin previo, asumimos setup 0
                else:
                    setup_time = self.S[prev_job][job]

                start_time = max(ct_machines[i], self.r[job])
                finish_time = start_time + setup_time + self.pt[i][job]
                tentative_ct.append(finish_time)

            # elegimos la máquina que termina antes
            index_machine = find_index_min(tentative_ct)

            # actualizamos ct_machines y last_job_machine
            prev_job = last_job_machine[index_machine]
            if prev_job == -1:
                setup_time = 0
            else:
                setup_time = self.S[prev_job][job]

            start_time = max(ct_machines[index_machine], self.r[job])
            ct_machines[index_machine] = start_time + setup_time + self.pt[index_machine][job]
            last_job_machine[index_machine] = job

            # guardamos el completion time del job en esa máquina
            ct[index_machine][pos] = ct_machines[index_machine]

        return ct, sequence

    def print_schedule(self, sequence, filename=None):
        """
        Imprime un Gantt mostrando tanto las tareas como los tiempos de setup (NAP).
        Usa la información de ct() (que ya incluye setups en los tiempos de finalización).
        """

        C_matrix, order = self.ct(sequence)
        gantt = Schedule()

        # Para cada máquina reconstruimos tareas y NAP de setup
        for m in range(self.machines):
            last_job = None

            for pos, job in enumerate(order):
                finish_time = C_matrix[m][pos]

                if finish_time == 0:
                    # Este trabajo no se ejecutó en esta máquina
                    continue

                # Setup entre último trabajo de la máquina y el actual
                if last_job is None:
                    setup_time = 0
                else:
                    setup_time = self.S[last_job][job]

                p = self.pt[m][job]

                # start_time real = finish_time - setup - p
                start_time = finish_time - setup_time - p

                # Bloque de setup (NAP)
                if setup_time > 0:
                    gantt.add_NAP(
                        NAP(
                            m,                    # máquina
                            start_time,           # inicio del setup
                            start_time + setup_time,  # fin del setup
                            ''
                        )
                    )

                # Bloque de proceso (Task)
                gantt.add_task(
                    Task(
                        job+1,                     # índice de trabajo
                        m,                       # máquina
                        start_time + setup_time, # inicio de proceso
                        finish_time              # fin de proceso
                    )
                )

                last_job = job

        gantt.print(filename)

    def random_solution(self):
        return random_sequence(self.jobs)




    def SumWjLj(self, sequence):
        """
        Calcula la Tardanza Ponderada Total para una secuencia dada.
        Soporta explícitamente la estructura de Lista de Listas [[M0...], [M1...]].
        """
        total_wt = 0.0
        
        
        # Si sequence[0] es una lista, asumimos estructura [[J1, J2], [J3...]]
        if len(sequence) > 0 and isinstance(sequence[0], list):
            
            # Lógica para Lista de Listas (Salida de HC1)
            for m in range(self.machines):
                time = 0.0
                last_job = None
                
                # Iteramos sobre los trabajos de la máquina m
                for job in sequence[m]:
                    # Setup
                    setup = self.S[last_job][job] if last_job is not None else 0
                    
                    # Release date
                    r_val = self.r[job] if hasattr(self, 'r') else 0
                    
                    # Tiempos
                    start_time = max(time, r_val)
                    finish = start_time + setup + self.pt[m][job]
                    
                    # Objetivo
                    tardiness = max(0, finish - self.dd[job])
                    total_wt += self.w[job] * tardiness
                    
                    # Actualizar
                    time = finish
                    last_job = job
                    
        else:
            
            # Esto mantiene compatibilidad si usas algoritmos genéticos 
            c_matrix, _ = self.ct(sequence)
            
            pass 

        return total_wt