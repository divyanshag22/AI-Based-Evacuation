

import heapq
import math
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

HAZARD_BLOCK_THRESHOLD = 3  
@dataclass
class GridElement:
    x: int
    y: int
    type: str                
    subtype: Optional[str] = None
    severity: Optional[int] = None  

class EvacuationRouter:
 

    def __init__(self):
        self.grid_size: int = 10
        self.obstacles: List[GridElement] = []
        self.exits: List[GridElement] = []
        self.people: List[GridElement] = []
        self.hazards: List[GridElement] = []

   
    def update_grid_size(self, size: int):
        self.grid_size = size
        self.clear_all()

    def clear_all(self):
        self.obstacles.clear()
        self.exits.clear()
        self.people.clear()
        self.hazards.clear()

    def add_element(self, x: int, y: int, element_type: str, **kwargs):
        elem = GridElement(x, y, element_type, **kwargs)
        if element_type == "obstacle":
            self.obstacles.append(elem)
        elif element_type == "exit":
            self.exits.append(elem)
        elif element_type == "person":
            self.people.append(elem)
        else:  
            self.hazards.append(elem)

  
    def find_optimal_routes(self, algorithm: str = "astar"
                            ) -> Dict[Tuple[int, int], List[Tuple[int, int]]]:
        algo = algorithm.lower()
        if algo not in {"astar", "dijkstra"}:
            raise ValueError("Unsupported algorithm (astar / dijkstra)")

        search = self._a_star if algo == "astar" else self._dijkstra
        routes: Dict[Tuple[int, int], List[Tuple[int, int]]] = {}

        for person in self.people:
            start = (person.x, person.y)
            best_path, best_cost = None, math.inf

            for exit_pt in self.exits:
                goal = (exit_pt.x, exit_pt.y)
                path = search(start, goal, person)
                if path:
                    cost = self._route_cost(path, person)
                    if cost < best_cost:
                        best_path, best_cost = path, cost
            if best_path:
                routes[start] = best_path
        return routes

  
    def _a_star(self, start, goal, person):
        open_set = [(0, start)]
        g = {start: 0}
        f = {start: self._heuristic(start, goal)}
        came = {}
        in_open = {start}

        while open_set:
            _, current = heapq.heappop(open_set)
            in_open.discard(current)
            if current == goal:
                return self._reconstruct(came, current)
            for n in self._neighbors(current):
                if self._blocked(n):
                    continue
                tentative = g[current] + self._move_cost(current, n, person)
                if tentative < g.get(n, math.inf):
                    came[n] = current
                    g[n] = tentative
                    f[n] = tentative + self._heuristic(n, goal)
                    if n not in in_open:
                        heapq.heappush(open_set, (f[n], n))
                        in_open.add(n)
        return None

    def _dijkstra(self, start, goal, person):
        pq = [(0, start)]
        dist = {start: 0}
        came = {}
        visited = set()

        while pq:
            d, u = heapq.heappop(pq)
            if u in visited:
                continue
            visited.add(u)
            if u == goal:
                return self._reconstruct(came, u)
            for v in self._neighbors(u):
                if self._blocked(v):
                    continue
                alt = d + self._move_cost(u, v, person)
                if alt < dist.get(v, math.inf):
                    dist[v] = alt
                    came[v] = u
                    heapq.heappush(pq, (alt, v))
        return None

    
    @staticmethod
    def _heuristic(a, b):  
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def _neighbors(self, pos):
        x, y = pos
        for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.grid_size and 0 <= ny < self.grid_size:
                yield nx, ny

   
    def _blocked(self, pos):
        
        if any((o.x, o.y) == pos for o in self.obstacles):
            return True
        
        for h in self.hazards:
            if (h.x, h.y) == pos and (h.severity or 1) >= HAZARD_BLOCK_THRESHOLD:
                return True
        return False

    def _move_cost(self, cur, nxt, person):
        base = 1.0
        nx, ny = nxt
        for h in self.hazards:
            if (h.x, h.y) == (nx, ny):
                mult = {
                    "fire": 5, "flood": 3, "earthquake": 4,
                    "gas_leak": 6, "blackout": 2, "chemical_spill": 8,
                }.get(h.type, 1)
                sev_factor = (h.severity or 1) / 10
                base *= mult * sev_factor
        
        base *= {
            "child": 1.3, "elderly": 1.5, "injured": 2.0, "adult": 1.0,
        }.get(person.subtype, 1.0)
        return base

    def _route_cost(self, route, person):
        return sum(self._move_cost(route[i], route[i + 1], person)
                   for i in range(len(route) - 1))

    @staticmethod
    def _reconstruct(came, cur):
        path = [cur]
        while cur in came:
            cur = came[cur]
            path.append(cur)
        return list(reversed(path))
