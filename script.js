document.addEventListener('DOMContentLoaded', function() {
    // Current state
    let currentGridSize = 10;
    let selectedElement = null;
    let selectedSubtype = null;
    let routes = {};
    let gridState = {};
    
    // DOM elements
    const gridElement = document.getElementById('grid');
    const gridSizeInput = document.getElementById('gridSize');
    const gridSizeValue = document.getElementById('gridSizeValue');
    const calculateBtn = document.getElementById('calculateBtn');
    const clearBtn = document.getElementById('clearBtn');
    const hazardControls = document.getElementById('hazardControls');
    const hazardSeverity = document.getElementById('hazardSeverity');
    const statsContent = document.getElementById('statsContent');
    const elementButtons = document.querySelectorAll('.element-btn');
    
    // Initialize grid
    function initializeGrid(size) {
        gridElement.innerHTML = '';
        gridElement.style.gridTemplateColumns = `repeat(${size}, 1fr)`;
        
        for (let y = 0; y < size; y++) {
            for (let x = 0; x < size; x++) {
                const cell = document.createElement('div');
                cell.className = 'grid-cell';
                cell.dataset.x = x;
                cell.dataset.y = y;
                
                cell.addEventListener('click', () => handleCellClick(x, y));
                
                gridElement.appendChild(cell);
                gridState[`${x},${y}`] = null;
            }
        }
    }
    
    // Handle cell clicks
    function handleCellClick(x, y) {
        if (!selectedElement) return;
        
        const cellKey = `${x},${y}`;
        const cell = document.querySelector(`.grid-cell[data-x="${x}"][data-y="${y}"]`);
        
        // Don't allow overwriting existing elements (except with obstacles)
        if (gridState[cellKey] && gridState[cellKey].type !== 'obstacle' && selectedElement !== 'obstacle') {
            return;
        }
        
        // Clear previous state
        cell.innerHTML = '';
        cell.classList.remove('person', 'exit', 'obstacle', 'fire', 'flood', 'earthquake', 
                               'gas_leak', 'blackout', 'chemical_spill', 'route-path');
        
        if (selectedElement === 'clear') {
            gridState[cellKey] = null;
            updateServerGrid(x, y, 'clear');
            return;
        }
        
        // Add new element
        const icon = document.createElement('i');
        let iconClass = '';
        
        switch(selectedElement) {
            case 'person':
                iconClass = 'fas fa-male person';
                if (selectedSubtype === 'child') iconClass = 'fas fa-child person';
                if (selectedSubtype === 'elderly') iconClass = 'fas fa-blind person';
                if (selectedSubtype === 'injured') iconClass = 'fas fa-wheelchair person';
                break;
            case 'exit':
                iconClass = 'fas fa-door-open exit';
                break;
            case 'obstacle':
                iconClass = 'fas fa-cube obstacle';
                break;
            case 'fire':
                iconClass = 'fas fa-fire fire';
                break;
            case 'flood':
                iconClass = 'fas fa-water flood';
                break;
            case 'earthquake':
                iconClass = 'fas fa-mountain earthquake';
                break;
            case 'gas_leak':
                iconClass = 'fas fa-smog gas_leak';
                break;
            case 'blackout':
                iconClass = 'fas fa-lightbulb blackout';
                break;
            case 'chemical_spill':
                iconClass = 'fas fa-flask chemical_spill';
                break;
        }
        
        icon.className = `element-icon ${iconClass}`;
        cell.appendChild(icon);
        cell.classList.add(selectedElement);
        
        // Update state
        gridState[cellKey] = {
            type: selectedElement,
            subtype: selectedSubtype,
            severity: ['fire', 'flood', 'earthquake', 'gas_leak', 'blackout', 'chemical_spill'].includes(selectedElement) 
                     ? parseInt(hazardSeverity.value) : null
        };
        
        // Update server
        updateServerGrid(x, y, selectedElement, selectedSubtype);
    }
    
    // Update server about grid changes
    function updateServerGrid(x, y, elementType, subtype = null) {
        if (elementType === 'clear') return;
        
        const severity = ['fire', 'flood', 'earthquake', 'gas_leak', 'blackout', 'chemical_spill'].includes(elementType) 
                         ? parseInt(hazardSeverity.value) : null;
        
        fetch('/add_element', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                x: x,
                y: y,
                type: elementType,
                subtype: subtype,
                severity: severity
            })
        })
        .then(response => response.json())
        .then(data => {
            if (data.status !== 'success') {
                console.error('Error adding element:', data.message);
            }
        })
        .catch(error => {
            console.error('Error:', error);
        });
    }
    
    // Calculate evacuation routes
    function calculateRoutes() {
        fetch('/calculate_routes')
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success') {
                routes = data.routes;
                displayRoutes(data.routes);
                displayStatistics(data.statistics);
            } else {
                alert(data.message);
            }
        })
        .catch(error => {
            console.error('Error:', error);
        });
    }
    
    // Display calculated routes
    function displayRoutes(routesData) {
        // First clear all route paths
        document.querySelectorAll('.route-path').forEach(el => {
            el.classList.remove('route-path');
        });
        
        // Add new route paths
        for (const [personPos, path] of Object.entries(routesData)) {
            const [x, y] = JSON.parse(personPos);
            const personCell = document.querySelector(`.grid-cell[data-x="${x}"][data-y="${y}"]`);
            
            // Highlight person cell
            personCell.classList.add('route-path');
            
            // Highlight path
            for (const [px, py] of path) {
                const pathCell = document.querySelector(`.grid-cell[data-x="${px}"][data-y="${py}"]`);
                if (pathCell) {
                    pathCell.classList.add('route-path');
                }
            }
        }
    }
    
    // Display statistics
    function displayStatistics(stats) {
        statsContent.innerHTML = `
            <div class="mb-2">
                <strong>People:</strong> ${stats.people_with_routes}/${stats.total_people} evacuated (${stats.success_rate}%)
            </div>
            <div class="mb-2">
                <strong>Execution Time:</strong> ${stats.execution_time}s
            </div>
            <div class="mb-2">
                <strong>Grid Size:</strong> ${stats.grid_info.size}x${stats.grid_info.size}
            </div>
            <div class="mb-2">
                <strong>Obstacles:</strong> ${stats.grid_info.obstacles.length}
            </div>
            <div class="mb-2">
                <strong>Exits:</strong> ${stats.grid_info.exits.length}
            </div>
            <div class="mb-2">
                <strong>Hazards:</strong> ${stats.grid_info.hazards.length}
            </div>
        `;
    }
    
    // Clear all elements
    function clearAll() {
        if (!confirm('Are you sure you want to clear the entire grid?')) return;
        
        fetch('/clear_all', {
            method: 'POST'
        })
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success') {
                initializeGrid(currentGridSize);
                routes = {};
                statsContent.innerHTML = '<p class="text-muted">Calculate routes to see statistics</p>';
            }
        })
        .catch(error => {
            console.error('Error:', error);
        });
    }
    
    // Update grid size
    function updateGridSize(size) {
        currentGridSize = size;
        gridSizeValue.textContent = size;
        
        fetch('/update_grid', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                size: size
            })
        })
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success') {
                initializeGrid(size);
                routes = {};
                statsContent.innerHTML = '<p class="text-muted">Calculate routes to see statistics</p>';
            }
        })
        .catch(error => {
            console.error('Error:', error);
        });
    }
    
    // Event listeners
    gridSizeInput.addEventListener('input', (e) => {
        updateGridSize(parseInt(e.target.value));
    });
    
    calculateBtn.addEventListener('click', calculateRoutes);
    clearBtn.addEventListener('click', clearAll);
    
    elementButtons.forEach(button => {
        button.addEventListener('click', () => {
            // Remove active class from all buttons
            elementButtons.forEach(btn => btn.classList.remove('active-element'));
            
            // Add active class to clicked button
            button.classList.add('active-element');
            
            // Set selected element
            selectedElement = button.dataset.type;
            selectedSubtype = button.dataset.subtype || null;
            
            // Show/hazard severity controls
            if (['fire', 'flood', 'earthquake', 'gas_leak', 'blackout', 'chemical_spill'].includes(selectedElement)) {
                hazardControls.style.display = 'block';
            } else {
                hazardControls.style.display = 'none';
            }
        });
    });
    
    hazardSeverity.addEventListener('input', (e) => {
        // Update severity value display if needed
    });
    
    // Initialize
    initializeGrid(currentGridSize);
});