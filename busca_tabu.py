
import random
import time
import csv


def gerar_instancia(m, alpha_inst, seed=None):
    if seed is not None:
        random.seed(seed)
    n = int(m ** alpha_inst)
    tempos = [random.randint(1, 100) for _ in range(n)]
    return n, tempos


def calcular_carga(alocacao, tempos, m):
    carga = [0] * m
    for t, maq in enumerate(alocacao):
        carga[maq] += tempos[t]
    return carga


def solucao_inicial_gulosa(n, m, tempos):
    carga = [0] * m
    alocacao = []
    for t in range(n):
        maq = min(range(m), key=lambda x: carga[x])
        alocacao.append(maq)
        carga[maq] += tempos[t]
    return alocacao


def busca_tabu(alocacao_ini, tempos, m, alpha_tabu=None, max_sem_melhora=1000):
   
    n = len(tempos)
    alocacao = list(alocacao_ini)
    carga = calcular_carga(alocacao, tempos, m)
    ms_atual = max(carga)

    melhor_sol = list(alocacao)
    melhor_ms  = ms_atual

    lista_tabu = {}
    iter_global = 0
    sem_melhora = 0
    iteracoes   = 0

    while sem_melhora < max_sem_melhora:
        iteracoes  += 1
        iter_global += 1

        # Limpa entradas expiradas
        expirados = [k for k, v in lista_tabu.items() if v <= iter_global]
        for k in expirados:
            del lista_tabu[k]

        # Busca melhor vizinho (melhor da vizinhança inteira)
        best_delta   = float("inf")   # diferença ao ms_atual do melhor vizinho
        best_t       = -1
        best_orig    = -1
        best_dest    = -1

        for t in range(n):
            maq_orig = alocacao[t]
            p_t      = tempos[t]

            # Aplica saída de maq_orig
            carga[maq_orig] -= p_t

            for maq_dest in range(m):
                if maq_dest == maq_orig:
                    continue

                carga[maq_dest] += p_t
                novo_ms = max(carga)
                carga[maq_dest] -= p_t

                delta = novo_ms - ms_atual  # <0 melhora, >0 piora

                eh_tabu = (t, maq_orig) in lista_tabu
                aspira  = (novo_ms < melhor_ms)

                if (not eh_tabu or aspira) and delta < best_delta:
                    best_delta = delta
                    best_t     = t
                    best_orig  = maq_orig
                    best_dest  = maq_dest

            carga[maq_orig] += p_t  # restaura

        if best_t == -1:
            sem_melhora += 1
            continue

        # Aplica o melhor movimento
        p_t = tempos[best_t]
        carga[best_orig] -= p_t
        carga[best_dest] += p_t
        alocacao[best_t]  = best_dest
        ms_atual += best_delta

        
        if alpha_tabu is None:
            d = random.randint(1, max(1, n))
        else:
            d = max(1, int(n * alpha_tabu))

        # Proíbe mover best_t de volta para best_orig
        lista_tabu[(best_t, best_orig)] = iter_global + d

        # Atualiza melhor global
        if ms_atual < melhor_ms:
            melhor_ms  = ms_atual
            melhor_sol = list(alocacao)
            sem_melhora = 0
        else:
            sem_melhora += 1

    return melhor_sol, melhor_ms, iteracoes

def executar_experimentos(output_file="resultados_tabu.csv"):
    valores_m      = [10, 20, 50]
    valores_alpha_inst = [1.5, 2.0]
    replicacoes    = 10
    max_sem_melhora = 1000

    # None = R (aleatório)
    alphas_tabu = [None, 0.01, 0.02, 0.03, 0.04,
                         0.05, 0.06, 0.07, 0.08, 0.09]

    def param_str(a): return "R" if a is None else str(a)

    fieldnames = ["heuristica", "n", "m", "replicacao", "tempo",
                  "iteracoes", "valor", "parametro"]

    with open(output_file, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for m in valores_m:
            for alpha_inst in valores_alpha_inst:
                for alpha_tabu in alphas_tabu:
                    ps = param_str(alpha_tabu)
                    n_esp = int(m ** alpha_inst)
                    print(f"\n=== m={m}, α_inst={alpha_inst}, n={n_esp}, α_tabu={ps} ===")

                    for rep in range(1, replicacoes + 1):
                        seed = m * 1000 + int(alpha_inst * 10) * 100 + rep
                        n, tempos = gerar_instancia(m, alpha_inst, seed=seed)
                        sol_ini   = solucao_inicial_gulosa(n, m, tempos)

                        t0 = time.time()
                        sol, ms, iters = busca_tabu(
                            sol_ini, tempos, m,
                            alpha_tabu=alpha_tabu,
                            max_sem_melhora=max_sem_melhora
                        )
                        elapsed = round(time.time() - t0, 4)

                        print(f"  Rep {rep:2d} | MS: {ms:6d} | Iters: {iters:6d} | t: {elapsed:.4f}s")
                        writer.writerow({
                            "heuristica": "busca_tabu",
                            "n": n, "m": m, "replicacao": rep,
                            "tempo": elapsed, "iteracoes": iters,
                            "valor": ms, "parametro": ps
                        })

    print(f"\nResultados salvos em: {output_file}")


if __name__ == "__main__":
    executar_experimentos()