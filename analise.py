

import csv
import sys
import os
from collections import defaultdict

# ─────────────────────────────────────────────
# Leitura dos CSVs
# ─────────────────────────────────────────────

def ler_csv(filepath):
    if not os.path.exists(filepath):
        print(f"[AVISO] Arquivo não encontrado: {filepath}")
        return []
    with open(filepath, newline="") as f:
        reader = csv.DictReader(f)
        rows = []
        for row in reader:
            rows.append({
                "heuristica": row["heuristica"],
                "n":          int(row["n"]),
                "m":          int(row["m"]),
                "replicacao": int(row["replicacao"]),
                "tempo":      float(row["tempo"]),
                "iteracoes":  int(row["iteracoes"]),
                "valor":      int(row["valor"]),
                "parametro":  row["parametro"],
            })
    return rows


def carregar_dados(*filepaths):
    dados = []
    for fp in filepaths:
        dados.extend(ler_csv(fp))
    return dados


# ─────────────────────────────────────────────
# Funções auxiliares
# ─────────────────────────────────────────────

def media(lista):
    return sum(lista) / len(lista) if lista else 0

def agrupar(dados, chave):
    grupos = defaultdict(list)
    for row in dados:
        grupos[chave(row)].append(row)
    return grupos

def sep(char="─", n=60):
    print(char * n)

# ─────────────────────────────────────────────
# Respostas às perguntas
# ─────────────────────────────────────────────

def pergunta_iteracoes(dados):
    sep("═")
    print("PERGUNTA 1: Qual a heurística que demandou mais iterações?")
    sep()

    por_heuristica = agrupar(dados, lambda r: r["heuristica"])
    resultado = {}
    for h, rows in por_heuristica.items():
        iters = [r["iteracoes"] for r in rows]
        resultado[h] = {
            "media":  media(iters),
            "max":    max(iters),
            "min":    min(iters),
            "total":  sum(iters),
        }

    print(f"{'Heurística':<35} {'Média':>10} {'Máx':>10} {'Total':>12}")
    sep("-")
    for h, v in sorted(resultado.items(), key=lambda x: -x[1]["media"]):
        print(f"  {h:<33} {v['media']:>10.1f} {v['max']:>10} {v['total']:>12}")

    vencedor = max(resultado, key=lambda h: resultado[h]["media"])
    print(f"\n→ RESPOSTA: '{vencedor}' demandou mais iterações "
          f"(média de {resultado[vencedor]['media']:.1f} por execução).\n")


def pergunta_tempo(dados):
    sep("═")
    print("PERGUNTA 2: Qual a heurística que demandou mais tempo?")
    sep()

    por_heuristica = agrupar(dados, lambda r: r["heuristica"])
    resultado = {}
    for h, rows in por_heuristica.items():
        tempos = [r["tempo"] for r in rows]
        resultado[h] = {
            "media": media(tempos),
            "max":   max(tempos),
            "total": sum(tempos),
        }

    print(f"{'Heurística':<35} {'Média (s)':>12} {'Máx (s)':>10} {'Total (s)':>12}")
    sep("-")
    for h, v in sorted(resultado.items(), key=lambda x: -x[1]["media"]):
        print(f"  {h:<33} {v['media']:>12.4f} {v['max']:>10.4f} {v['total']:>12.2f}")

    vencedor = max(resultado, key=lambda h: resultado[h]["media"])
    print(f"\n→ RESPOSTA: '{vencedor}' demandou mais tempo "
          f"(média de {resultado[vencedor]['media']:.4f}s por execução).\n")


def pergunta_qualidade(dados):
    sep("═")
    print("PERGUNTA 3: Qual a heurística encontrou resultados com maior qualidade?")
    sep()
    print("  (menor makespan = melhor qualidade)")
    sep("-")

    # Agrupa por (heuristica, n, m) para comparação justa por instância
    por_instancia = agrupar(dados, lambda r: (r["n"], r["m"], r["replicacao"]))

    # Para cada heurística, compara o makespan médio
    por_heuristica = agrupar(dados, lambda r: r["heuristica"])
    resultado = {}
    for h, rows in por_heuristica.items():
        valores = [r["valor"] for r in rows]
        resultado[h] = {
            "media": media(valores),
            "min":   min(valores),
            "max":   max(valores),
        }

    print(f"{'Heurística':<35} {'MS Médio':>10} {'MS Mín':>10} {'MS Máx':>10}")
    sep("-")
    for h, v in sorted(resultado.items(), key=lambda x: x[1]["media"]):
        print(f"  {h:<33} {v['media']:>10.1f} {v['min']:>10} {v['max']:>10}")

    vencedor = min(resultado, key=lambda h: resultado[h]["media"])
    print(f"\n→ RESPOSTA: '{vencedor}' encontrou maior qualidade "
          f"(makespan médio de {resultado[vencedor]['media']:.1f}).\n")


def pergunta_melhor_parametro(dados):
    sep("═")
    print("PERGUNTA 4: Quais os parâmetros que garantem maior qualidade dos resultados?")
    sep()

    # Separa heurísticas que têm parâmetro variável
    com_parametro = [r for r in dados if r["parametro"] not in ("NA", "")]
    if not com_parametro:
        print("  Nenhuma heurística com parâmetro variável encontrada nos dados.\n")
        return

    por_h = agrupar(com_parametro, lambda r: r["heuristica"])
    for h, rows in por_h.items():
        print(f"\n  Heurística: {h}")
        por_param = agrupar(rows, lambda r: r["parametro"])
        ranking = []
        for param, prows in por_param.items():
            valores = [r["valor"] for r in prows]
            ranking.append((param, media(valores), min(valores)))
        ranking.sort(key=lambda x: x[1])  # menor makespan = melhor
        print(f"  {'Parâmetro':>12} {'MS Médio':>12} {'MS Mín':>10}")
        sep("-", 40)
        for param, med, mn in ranking:
            print(f"    {param:>10} {med:>12.1f} {mn:>10}")
        melhor = ranking[0]
        print(f"\n  → MELHOR PARÂMETRO: {melhor[0]}  "
              f"(makespan médio = {melhor[1]:.1f})")

    print()


def pergunta_parametro_rapido(dados):
    sep("═")
    print("PERGUNTA 5: Quais os parâmetros mais rápidos?")
    sep()

    com_parametro = [r for r in dados if r["parametro"] not in ("NA", "")]
    if not com_parametro:
        print("  Nenhuma heurística com parâmetro variável encontrada nos dados.\n")
        return

    por_h = agrupar(com_parametro, lambda r: r["heuristica"])
    for h, rows in por_h.items():
        print(f"\n  Heurística: {h}")
        por_param = agrupar(rows, lambda r: r["parametro"])
        ranking = []
        for param, prows in por_param.items():
            tempos = [r["tempo"] for r in prows]
            ranking.append((param, media(tempos), min(tempos)))
        ranking.sort(key=lambda x: x[1])  # menor tempo = mais rápido
        print(f"  {'Parâmetro':>12} {'t Médio (s)':>14} {'t Mín (s)':>12}")
        sep("-", 44)
        for param, med, mn in ranking:
            print(f"    {param:>10} {med:>14.4f} {mn:>12.4f}")
        mais_rapido = ranking[0]
        print(f"\n  → PARÂMETRO MAIS RÁPIDO: {mais_rapido[0]}  "
              f"(tempo médio = {mais_rapido[1]:.4f}s)")

    print()


def resumo_por_instancia(dados):
    sep("═")
    print("RESUMO: Desempenho médio por tamanho de instância")
    sep()

    por_hm = agrupar(dados, lambda r: (r["heuristica"], r["m"]))
    print(f"{'Heurística':<35} {'m':>5} {'n':>5} {'MS Médio':>10} "
          f"{'t Médio':>10} {'Iters Médio':>13}")
    sep("-")
    for (h, m), rows in sorted(por_hm.items(), key=lambda x: (x[0][0], x[0][1])):
        n_vals = list({r["n"] for r in rows})
        n_str  = str(n_vals[0]) if len(n_vals) == 1 else str(n_vals)
        ms_med = media([r["valor"]    for r in rows])
        t_med  = media([r["tempo"]    for r in rows])
        it_med = media([r["iteracoes"] for r in rows])
        print(f"  {h:<33} {m:>5} {n_str:>5} {ms_med:>10.1f} "
              f"{t_med:>10.4f} {it_med:>13.1f}")
    print()


# ─────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────

def main():
    if len(sys.argv) > 1:
        arquivos = sys.argv[1:]
    else:
        # padrão: busca os CSVs na mesma pasta do script
        base = os.path.dirname(os.path.abspath(__file__))
        arquivos = [
            os.path.join(base, "resultados_primeira_melhora.csv"),
            os.path.join(base, "resultados_tabu.csv"),
        ]

    dados = carregar_dados(*arquivos)
    if not dados:
        print("Nenhum dado carregado. Verifique os arquivos CSV.")
        sys.exit(1)

    print(f"\n{'═'*60}")
    print(f"  ANÁLISE DE RESULTADOS — Busca Local e Busca Tabu")
    print(f"  Total de experimentos carregados: {len(dados)}")
    heuristicas = sorted({r['heuristica'] for r in dados})
    print(f"  Heurísticas encontradas: {', '.join(heuristicas)}")
    print(f"{'═'*60}\n")

    pergunta_iteracoes(dados)
    pergunta_tempo(dados)
    pergunta_qualidade(dados)
    pergunta_melhor_parametro(dados)
    pergunta_parametro_rapido(dados)
    resumo_por_instancia(dados)

    sep("═")
    print("Análise concluída.")
    sep("═")


if __name__ == "__main__":
    main()