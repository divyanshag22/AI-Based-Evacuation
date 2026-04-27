import heapq
from typing import List, Tuple, Optional, Set, Dict

def find_optimal_path(
    start: Tuple[int, int],
    exit_point: Tuple[int, int],
    obstacles: List[Tuple[int, int]],
    hazard_map: 'np.ndarray',
    width: int,
    height: int
) -> Optional[List[Tuple[int, int]]]:
    """
    Find the optimal path from start to exit_point on a grid considering obstacles and hazard map.

    Uses Dijkstra's algorithm with hazard intensity as additional cost.

    Args:
        start: Starting coordinate (x, y).
        exit_point: Exit coordinate (x, y).
        obstacles: List of obstacle coordinates.
        hazard_map: 2D array with hazard intensity values.
        width: Width of the grid.
        height: Height of the grid.

    Returns:
        List of coordinates forming the path, or None if no path found.
    """
    start = tuple(start)
    exit_point = tuple(exit_point)
    obstacles_set: Set[Tuple[int, int]] = set(tuple(obs) for obs in obstacles)

    if (start in obstacles_set or exit_point in obstacles_set or
        not (0 <= start[0] < width and 0 <= start[1] < height) or
        not (0 <= exit_point[0] < width and 0 <= exit_point[1] < height)):
        return None

    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # Up, Down, Left, Right
    heap: List[Tuple[float, int, int]] = []
    heapq.heappush(heap, (0, start[0], start[1]))

    visited: Dict[Tuple[int, int], float] = {start: 0}
    came_from: Dict[Tuple[int, int], Optional[Tuple[int, int]]] = {start: None}

    while heap:
        current_cost, x, y = heapq.heappop(heap)
        current_pos = (x, y)

        if current_pos == exit_point:
            path = []
            while current_pos is not None:
                path.append(current_pos)
                current_pos = came_from[current_pos]
            return path[::-1]

        for dx, dy in directions:
            nx_, ny = x + dx, y + dy
            neighbor_pos = (nx_, ny)

            if (0 <= nx_ < width and 0 <= ny < height and
                neighbor_pos not in obstacles_set):

                hazard_cost = hazard_map[nx_, ny] * 10  # Weight hazard heavily
                new_cost = current_cost + 1 + hazard_cost  # Base cost + hazard cost

                if neighbor_pos not in visited or new_cost < visited[neighbor_pos]:
                    visited[neighbor_pos] = new_cost
                    came_from[neighbor_pos] = current_pos
                    heapq.heappush(heap, (new_cost, nx_, ny))

    return None
