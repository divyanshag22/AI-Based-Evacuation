import numpy as np
from scipy.ndimage import gaussian_filter
from typing import Tuple

class HazardSimulator:
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.reset_hazards()
    
    def update_dimensions(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        self.reset_hazards()
    
    def reset_hazards(self) -> None:
        self.hazard_map = np.zeros((self.width, self.height), dtype=float)
    
    def simulate_hazard(
        self,
        hazard_type: str,
        origin: Tuple[int, int],    # <-- Use Tuple here instead of tuple[int, int]
        intensity: float = 1.0,
        spread_rate: float = 0.1
    ) -> np.ndarray:
        """
        Simulate a hazard spreading from an origin point.

        Parameters:
        - hazard_type: Type of hazard ('fire', 'chemical', 'flood')
        - origin: (x, y) tuple indicating hazard origin
        - intensity: Initial intensity at origin
        - spread_rate: Rate at which hazard intensity decays with distance

        Returns:
        - hazard_map: 2D numpy array with hazard intensities normalized between 0 and 1
        """
        self.reset_hazards()
        
        x0, y0 = origin
        
        if not (0 <= x0 < self.width and 0 <= y0 < self.height):
            raise ValueError("Origin point outside of floor plan dimensions")
        
        # Initialize hazard intensity at origin
        self.hazard_map[x0, y0] = intensity
        
        # Create grid of coordinates
        x = np.arange(self.width).reshape(-1, 1)  # shape (width, 1)
        y = np.arange(self.height).reshape(1, -1) # shape (1, height)
        
        # Calculate distances or weighted distances
        dx = np.abs(x - x0)
        dy = np.abs(y - y0)
        
        if hazard_type == 'fire':
            # Linear decay with distance, then Gaussian smoothing
            distances = np.sqrt(dx**2 + dy**2)
            # Avoid division by zero at origin (already set)
            with np.errstate(divide='ignore', invalid='ignore'):
                hazard_values = np.maximum(0, intensity - spread_rate * distances)
            self.hazard_map = hazard_values
            self.hazard_map = gaussian_filter(self.hazard_map, sigma=1)
            
        elif hazard_type == 'chemical':
            # Directional bias: y_dist counts double
            self.hazard_map = intensity * np.exp(-spread_rate * (dx + 2 * dy))
            
        elif hazard_type == 'flood':
            # Slower spread vertically (stairs)
            self.hazard_map = intensity * np.exp(-spread_rate * (dx + 1.5 * dy))
        
        else:
            raise ValueError(f"Unsupported hazard type: {hazard_type}")
        
        # Normalize hazard values to 0..1 range (if max is 0, keep zeros)
        max_val = np.max(self.hazard_map)
        if max_val > 0:
            self.hazard_map /= max_val
        
        return self.hazard_map
