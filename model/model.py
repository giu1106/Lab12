import networkx as nx
from database.dao import DAO


class Model:
    FATTORI_STRADA = {
        "autostrada": 1.0,
        "statale": 1.5,
        "sterrata": 2.0,
    }

    def __init__(self):
        self.G = nx.Graph()
        self._best_path = []
        self._best_cost = float("inf")

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        self.G.clear()

        magazzini_map = DAO.get_all_magazzini()
        rotte = DAO.get_rotte_by_year(year)

        if magazzini_map is None or rotte is None:
            return

        for r in rotte:
            id1, id2 = r["id_m1"], r["id_m2"]
            if id1 in magazzini_map and id2 in magazzini_map:
                m1 = magazzini_map[id1]
                m2 = magazzini_map[id2]
                fattore = self.FATTORI_STRADA.get(r["tipo_strada"], 1.0)
                peso = r["distanza"] * fattore
                self.G.add_edge(m1, m2, weight=peso)

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        if self.G.number_of_edges() == 0:
            return None, None

        pesi = [data["weight"] for _, _, data in self.G.edges(data=True)]
        return min(pesi), max(pesi)

    def count_edges_by_threshold(self, soglia: float):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        minori = 0
        maggiori = 0
        for _, _, data in self.G.edges(data=True):
            w = data["weight"]
            if w < soglia:
                minori += 1
            elif w > soglia:
                maggiori += 1
        return minori, maggiori

    """Implementare la parte di ricerca del cammino minimo"""
    def get_cammino_minimo(self, soglia: float):

        subG = nx.Graph()
        for u, v, data in self.G.edges(data=True):
            if data["weight"] > soglia:
                subG.add_edge(u, v, weight=data["weight"])

        if subG.number_of_edges() < 2:
            return [], 0.0


        path_nx, cost_nx = self._cammino_minimo_networkx(subG)

        path_rec, cost_rec = self._cammino_minimo_ricorsivo(subG)

        if path_nx:
            assert round(cost_nx, 4) == round(cost_rec, 4), "Incoerenza tra NetworkX e Ricorsione!"

        return path_nx, cost_nx

    def _cammino_minimo_networkx(self, subG: nx.Graph):
        best_path = []
        best_cost = float("inf")

        for source, (distances, paths) in nx.all_pairs_dijkstra(subG, weight="weight"):
            for target, path in paths.items():
                # Almeno 2 archi => almeno 3 nodi
                if len(path) >= 3:
                    cost = distances[target]
                    if cost < best_cost:
                        best_cost = cost
                        best_path = path

        return (best_path, best_cost) if best_path else ([], 0.0)

    def _cammino_minimo_ricorsivo(self, subG: nx.Graph):

        self._best_path = []
        self._best_cost = float("inf")

        for nodo_partenza in subG.nodes():
            self._ricorsione(subG, [nodo_partenza], {nodo_partenza}, 0.0)

        return (self._best_path, self._best_cost) if self._best_path else ([], 0.0)

    def _ricorsione(self, subG: nx.Graph, parziale: list, visitati: set, costo_corrente: float):
        if len(parziale) >= 3 and costo_corrente < self._best_cost:
            self._best_cost = costo_corrente
            self._best_path = parziale.copy()

        ultimo = parziale[-1]
        for vicino in subG.neighbors(ultimo):
            if vicino not in visitati:
                peso_arco = subG[ultimo][vicino]["weight"]
                if costo_corrente + peso_arco < self._best_cost:
                    parziale.append(vicino)
                    visitati.add(vicino)
                    self._ricorsione(subG, parziale, visitati, costo_corrente + peso_arco)
                    visitati.remove(vicino)
                    parziale.pop()
