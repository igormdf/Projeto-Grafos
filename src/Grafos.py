import heapq

INF = float("inf")
X, Y = 3, 4  # dois últimos dígitos do CPF (0 vira 5)
VERTICES = ["CD", "P1", "P2", "P3", "P4", "P5", "HR"]


def criar_grafo():
    return {
        "CD": {"P1": X + 2, "P2": Y + 4},
        "P1": {"P2": 2, "P3": X + Y},
        "P2": {"P3": 3, "P4": Y + 5},
        "P3": {"P4": 4, "P5": X + 3},
        "P4": {"HR": 6},
        "P5": {"HR": Y + 1},
        "HR": {},
    }


def caminho(pi, destino):
    c = []
    while destino is not None:
        c.insert(0, destino)
        destino = pi[destino]
    return c


def dijkstra(g, origem="CD"):
    d = {v: INF for v in g}
    pi = {v: None for v in g}
    d[origem] = 0
    fila = [(0, origem)]          # heap: (distância, vértice)
    fechados = set()

    print("Fechado | Abertos                | " + " ".join(f"{v:>6}" for v in VERTICES))
    while fila:
        du, u = heapq.heappop(fila)
        if u in fechados:
            continue
        fechados.add(u)           # guloso: d[u] agora é considerado definitivo

        for v, w in g[u].items():
            if du + w < d[v]:
                if v in fechados:
                    print(f"   !!! {u}->{v}: {du} + ({w}) = {du + w} < {d[v]}, "
                          f"mas {v} já está FECHADO -> ignorado")
                    continue
                d[v] = du + w
                pi[v] = u
                heapq.heappush(fila, (d[v], v))

        abertos = sorted((d[v], v) for v in g if v not in fechados and d[v] < INF)
        txt_abertos = ", ".join(f"{v}({dv})" for dv, v in abertos) or "-"
        celulas = " ".join(f"{str(d[v]).replace('inf', '∞') + '/' + (pi[v] or '-'):>6}"
                           for v in VERTICES)
        print(f"{u + '(' + str(du) + ')':<7} | {txt_abertos:<22} | {celulas}")
    return d, pi


def bellman_ford(g, origem="CD"):
    d = {v: INF for v in g}
    d[origem] = 0
    arestas = [(u, v, w) for u in g for v, w in g[u].items()]

    for rodada in range(1, len(g)):              # V - 1 rodadas
        for u, v, w in arestas:
            if d[u] + w < d[v]:
                d[v] = d[u] + w
        print(f"Rodada {rodada}: " + "  ".join(f"{v}={d[v]}" for v in VERTICES))

    for u, v, w in arestas:                      # rodada extra de verificação
        if d[u] + w < d[v]:
            print(f"Rodada extra: {u}->{v} ainda melhora ({d[u]} + ({w}) < {d[v]})"
                  f" -> CICLO NEGATIVO, caminho mínimo não existe")
            return
    print("Rodada extra: nada melhora -> não há ciclo negativo")


print(f"===== ETAPA 1: Dijkstra (X = {X}, Y = {Y}) =====  [células = d/π]")
g = criar_grafo()
d, pi = dijkstra(g)
print("Caminho mínimo:", " -> ".join(caminho(pi, "HR")), "| custo:", d["HR"])

print("\n===== CENÁRIO A: interdição de P2 -> P3 =====")
invalidos = [v for v in VERTICES if "P3" in caminho(pi, v)]   # subárvore de P3
print("Entradas invalidadas (dependiam de P2->P3):", invalidos)
g = criar_grafo()
del g["P2"]["P3"]
d2, pi2 = dijkstra(g)
for v in invalidos:
    print(f"   {v}: {d[v]} -> {d2[v]}")
print("Caminho mínimo:", " -> ".join(caminho(pi2, "HR")), "| custo:", d2["HR"])

print("\n===== CENÁRIO B: túnel P4 -> P3 com custo -8 =====")
g = criar_grafo()
g["P4"]["P3"] = -8
print(f"Ciclo P3 -> P4 -> P3 = {g['P3']['P4']} + ({g['P4']['P3']}) = "
      f"{g['P3']['P4'] + g['P4']['P3']}")
print("\n-- Dijkstra (resultado NÃO confiável):")
d3, pi3 = dijkstra(g)
print("Dijkstra diz:", " -> ".join(caminho(pi3, "HR")), "| custo:", d3["HR"])
print("\n-- Bellman-Ford:")
bellman_ford(g)