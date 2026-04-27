import heapq

class EvacuationRouter:
    def __init__(self):
        self.grid_size = 10
        self.obstacles = set()
        self.exits = set()
        self.people = {} 
        self.disaster_map = {}  

        
        self.disaster_weights = {
            'fire': 5,
            'flood': 4,
            'earthquake': 3,
            'gas_leak': 6,
            'blackout': 2,
            'chemical_spill': 5
        }

        
        self.person_priority = {
            'child': 1,
            'elderly': 2,
            'injured': 3,
            'adult': 4
        }

    def update_grid_size(self, size):
        self.grid_size = size

    def add_element(self, x, y, element_type, subtype=None, severity=None):
        if element_type == 'obstacle':
            self.obstacles.add((x, y))
        elif element_type == 'exit':
            self.exits.add((x, y))
        elif element_type == 'person':
            self.people[(x, y)] = subtype or 'adult'
        else:
            self.disaster_map[(x, y)] = (element_type, severity or 3)

    def clear_all(self):
        self.obstacles.clear()
        self.exits.clear()
        self.people.clear()
        self.disaster_map.clear()

    def is_valid(self, x, y):
        return 0 <= x < self.grid_size and 0 <= y < self.grid_size

    def get_cost(self, x, y):
        if (x, y) in self.obstacles:
            return float('inf')
        if (x, y) in self.disaster_map:
            dtype, severity = self.disaster_map[(x, y)]
            base_weight = self.disaster_weights.get(dtype, 5)
            return 1 + base_weight * (severity or 1)
        return 1

    def get_neighbors(self, x, y):
        neighbors = []
        for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
            nx, ny = x + dx, y + dy
            if self.is_valid(nx, ny) and (nx, ny) not in self.obstacles:
                neighbors.append((nx, ny))
        return neighbors

    def dijkstra(self, start):
        heap = []
        heapq.heappush(heap, (0, start))
        visited = {start: (0, None)}

        while heap:
            current_dist, current_node = heapq.heappop(heap)

            if current_node in self.exits:
                path = []
                while current_node is not None:
                    path.append(current_node)
                    _, current_node = visited[current_node]
                path.reverse()
                return path

            for neighbor in self.get_neighbors(*current_node):
                cost = self.get_cost(*neighbor)
                if cost == float('inf'):
                    continue
                new_dist = current_dist + cost
                if neighbor not in visited or new_dist < visited[neighbor][0]:
                    visited[neighbor] = (new_dist, current_node)
                    heapq.heappush(heap, (new_dist, neighbor))

        return []

    def find_optimal_routes(self):
      
        sorted_people = sorted(self.people.items(), key=lambda item: self.person_priority.get(item[1], 5))
        routes = {}

        for person_pos, person_type in sorted_people:
            path = self.dijkstra(person_pos)
            if path:
                routes[person_pos] = path

        return routes
