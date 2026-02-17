import random
import time
import csv

def calcular_makespan(solucao, n_maquinas, tempos_tarefas):
    """Calcula o tempo da máquina com maior carga (Makespan)."""
    cargas = [0] * n_maquinas
    for tarefa_idx, maquina_idx in enumerate(solucao):
        cargas[maquina_idx] += tempos_tarefas[tarefa_idx]
    return max(cargas)

def primeira_melhora(solucao, n_tarefas, n_maquinas, tempos_tarefas):
    """Explora a vizinhança e retorna a primeira solução melhor encontrada."""
    melhor_valor = calcular_makespan(solucao, n_maquinas, tempos_tarefas)
    indices_tarefas = list(range(n_tarefas))
    random.shuffle(indices_tarefas) 
    
    for i in indices_tarefas:
        maquina_original = solucao[i]
        for m in range(n_maquinas):
            if m == maquina_original:
                continue
            
            solucao[i] = m
            novo_valor = calcular_makespan(solucao, n_maquinas, tempos_tarefas)
            
            if novo_valor < melhor_valor:
                return solucao, novo_valor, True 
            
            solucao[i] = maquina_original 
            
    return solucao, melhor_valor, False

def executar_experimentos():
    m_values = [10, 20, 50]
    k_values = [1.5, 2.0]
    replicacoes = 10
    # Alterado para .csv conforme solicitado
    arquivo_nome = "resultados_primeira_melhora.csv"

    with open(arquivo_nome, "w", newline="") as csvfile:
        colunas = ["heuristica", "n", "m", "replicacao", "tempo", "iteracoes", "valor", "parametro"]
        writer = csv.DictWriter(csvfile, fieldnames=colunas)
        writer.writeheader()

        for m in m_values:
            for k in k_values:
                # n = m * k conforme o enunciado (m máquinas * fator k)
                n = int(m ** k)
                
                tempos_tarefas = [random.randint(1, 100) for _ in range(n)]
                
                print(f"\n>>> Rodando para m={m}, n={n}...")

                for rep in range(1, replicacoes + 1):
                    start_time = time.time()
                    
                    solucao = [random.randint(0, m - 1) for _ in range(n)]
                    
                    iters = 0
                    melhorando = True
                    while melhorando:
                        iters += 1
                        solucao, ms, melhorou = primeira_melhora(solucao, n, m, tempos_tarefas)
                        if not melhorou:
                            melhorando = False
                    
                    elapsed = time.time() - start_time
                    
                    # Exibição no seu padrão
                    print(f"  Rep {rep:2d} | MS: {ms:6d} | Iters: {iters:6d} | t: {elapsed:.4f}s")
                    
                    # Gravação no CSV
                    writer.writerow({
                        "heuristica": "monotona",
                        "n": n, 
                        "m": m, 
                        "replicacao": rep,
                        "tempo": f"{elapsed:.4f}", 
                        "iteracoes": iters,
                        "valor": ms, 
                        "parametro": "NA"
                    })

    print(f"\nSimulação concluída. Resultados salvos em: {arquivo_nome}")

if __name__ == "__main__":
    executar_experimentos()