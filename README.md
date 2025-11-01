# Hexagonal Minesweeper Game

A unique twist on the classic Minesweeper game featuring hexagonal tiles instead of traditional squares. Built with Python and Tkinter, this implementation showcases advanced geometric algorithms, hexagonal grid mathematics, and efficient memory optimization.

## 🛠️ Requirements

- Python 3.12 or higher
- tkinter (included with Python)
- numpy (for memory optimization)

Install numpy if not already installed:
```bash
pip install numpy
```

## 🚀 How to Run

1. Navigate to the hex-minesweeper directory:
```bash
cd hex-minesweeper
```

2. Run the game:
```bash
python hex-minesweeper.py
```

## 📁 Project Structure

```
hex-minesweeper/
├── core.py              # Game engine with hexagonal neighbor logic
├── helpers.py           # Level configs and hexagonal map generators
├── widgets.py           # Custom Tkinter widgets
├── static.py            # UI styles and configurations
├── hex-minesweeper.py   # Main application with hexagonal rendering
└── resource/
    └── images/
        └── mine.ico     # Application icon
```

## 🎮 How to Play

### Controls
- **Left Click**: Reveal a hexagonal cell
- **Right Click**: Cycle through marking states (empty → flag → question mark → empty)
  - **Flag (F)**: Mark definite bomb (counts toward flag counter)
  - **Question Mark (?)**: Mark uncertain cell (doesn't count toward flags)

### Menu Options
**Game Menu:**
- **Start**: Begin a new game with fresh random mine placement
- **Reset**: Restart the current game with the same mine positions
- **Exit**: Close the application

**Map Menu:**
- Select preset difficulty levels
- **Custom**: Design your own hexagonal map

### Game Rules
- **Objective**: Reveal all cells that don't contain bombs
- Numbers indicate adjacent bomb count (6 neighbors max in hexagonal grid)
- Clicking a bomb = game over
- Revealing all safe cells = victory
- First click is always safe (center + 6 neighbors = 7 cells protected)

## 🌟 Feature Highlights

### 1. Hexagonal Grid System
The game implements a true hexagonal grid using axial coordinate mathematics. Unlike traditional square grids, hexagons provide exactly 6 neighbors for each cell, creating more balanced gameplay.

**Implementation Details:**
- **Offset Coordinate System**: Uses odd-row offset coordinates where odd rows are shifted horizontally
- **Hexagonal Region Shape**: Maps are defined by a radius parameter, creating a perfect hexagonal boundary rather than a rectangular grid
- **Cell Count Formula**: For radius R, the hexagon contains exactly `3R² + 3R + 1` cells
- **Coordinate Conversion**: Implements axial-to-offset coordinate transformations for distance calculations using the cube coordinate system (q, r, s where q+r+s=0)

### 2. Six-Directional Neighbor Detection
Each hexagonal cell has exactly six neighbors, unlike the 8 neighbors in traditional Minesweeper. The neighbor calculation adjusts based on row parity:

**Dynamic Neighbor Logic:**
- **Even Rows**: Neighbors are at offsets (-1,-1), (-1,0), (0,-1), (0,1), (1,-1), (1,0)
- **Odd Rows**: Neighbors are at offsets (-1,0), (-1,1), (0,-1), (0,1), (1,0), (1,1)
- This parity-based system ensures proper tessellation of the hexagonal grid
- Mine counting algorithm iterates through all 6 directions to calculate adjacent bomb counts

### 3. First-Click Protection System
The game guarantees a safe start by protecting not just the first clicked cell, but also all 6 surrounding neighbors:

**Protection Mechanism:**
- Identifies the clicked position and calculates all 6 hexagonal neighbors
- Marks these 7 cells (1 center + 6 neighbors) as protected zones
- Randomly distributes bombs only among unprotected cells
- Ensures the first click always reveals an opening, never a number or bomb
- Works seamlessly with the hexagonal region boundary constraints

### 4. Canvas-Based Hexagonal Rendering
Instead of using a traditional button grid, the UI uses Tkinter Canvas with polygon rendering for authentic hexagonal shapes:

**Rendering Pipeline:**
- **Polygon Generation**: Each hexagon is drawn as a 6-vertex polygon using trigonometric calculations
- **Pixel-to-Hex Mapping**: Mouse clicks are converted to hexagonal coordinates through distance-based detection
- **Dynamic Positioning**: Hexagons are positioned using a 1.5x horizontal offset and √3 vertical spacing for proper tessellation
- **Color-Coded States**: Different fill colors represent unknown (gray), flagged (orange), questioned (yellow), revealed (light gray), and bomb (red) states
- **Click Detection Algorithm**: Finds the nearest hexagon center within valid radius to handle edge cases near cell boundaries

### 5. Breadth-First Search (BFS) Flood Fill
When clicking on an empty cell (0 adjacent bombs), the game uses BFS to efficiently reveal all connected empty cells and their numeric boundaries:

**BFS Implementation:**
- Initializes a queue with the clicked zero-value cell
- Processes cells level-by-level, exploring all 6 hexagonal neighbors
- Reveals empty cells and adds them to the queue for further expansion
- Stops expansion at numbered cells (1-6) but reveals them as boundaries
- Skips bombs to prevent accidental reveals
- Respects hexagonal region boundaries to avoid revealing cells outside the playable area

### 6. Memory-Optimized Data Structures
The game uses NumPy arrays for efficient memory usage and fast operations on large grids:

**Optimization Strategies:**
- **Grid Storage**: Uses `numpy.int8` for the mine grid, storing values from -1 (bomb) to 6 (max neighbors)
- **Revealed State**: Uses `numpy.bool_` for the revealed array, consuming only 1 bit per cell
- **Bomb Positions**: Stored as a set of tuples for O(1) membership checking
- **In-Place Updates**: Grid construction modifies arrays in-place to minimize memory allocations
- Significantly reduces memory footprint compared to nested Python lists, especially for large maps

### 7. Interactive GUI with Custom Widgets
Built entirely with Tkinter, featuring custom reusable components:

**Custom Widgets:**
- **CounterLabel**: Auto-updating label with increment/decrement methods for move counter
- **TimerLabel**: Self-ticking timer that starts on first click and stops on game end
- **MapParamsInputDialog**: Modal dialog with real-time validation for custom map creation
- **MessageLabel**: Temporary message display with auto-fade effect (700ms duration)
- **Status Bar**: Displays steps taken, elapsed time, and flag count (current/total format)

### 8. Multiple Difficulty Levels
Pre-configured difficulty levels with balanced challenge:

**Level Configuration:**
- **Beginner**: Radius 4 (37 cells), 10 bombs, ~27% density
- **Intermediate**: Radius 7 (133 cells), 30 bombs, ~22.5% density
- **Advanced**: Radius 10 (271 cells), 80 bombs, ~29.5% density
- **Custom Mode**: Allows players to specify any radius (≥2) and bomb count with real-time cell count preview

### 9. Intelligent Mark System
Right-click cycling through three states with visual and functional distinctions:

**Mark States:**
- **Empty**: Default unrevealed gray hexagon
- **Flag (F)**: Orange background with red 'F' text, counts toward total flags
- **Question Mark (?)**: Yellow background with blue '?' text, doesn't affect flag counter
- **Cycle Logic**: Empty → Flag → Question → Empty (seamless loop)
- Marks are preserved until cells are revealed or game is reset

### 10. Visual Feedback System
Color-coded numbers and states provide intuitive gameplay:

**Number Colors:**
- 1: Black (common, low threat)
- 2: Blue (moderate)
- 3: Red (significant threat)
- 4: Brown (high density)
- 5: Yellow (very high density)
- 6: Magenta (maximum neighbors)

**Game State Indicators:**
- Temporary message splashes for game events (new game, reset, win, lose)
- Modal dialogs for game over (error message) and victory (info message)
- Disabled click handling after game completion

## 🎨 UI Features

### Hexagonal Canvas Rendering
- **Canvas-Based**: Uses Tkinter Canvas instead of Button grid for authentic polygon shapes
- **Polygon Drawing**: Each hexagon is a 6-vertex polygon with 30-degree rotation
- **Dynamic Sizing**: Automatically calculates canvas dimensions based on grid size
- **Click Detection**: Pixel-to-hex coordinate mapping with distance-based accuracy

### Status Bar
- **Steps**: Total number of moves made (auto-increments on each reveal)
- **Time**: Elapsed time since first click in seconds (auto-starts, auto-stops)
- **Flags**: Displayed as `current/total` format (e.g., `3/10` means 3 flags placed out of 10 total bombs)

### Visual Indicators
- **Unknown Cell**: Gray hexagon (#BBBBBB) with dark outline
- **Flag (F)**: Orange hexagon (#FFA500) with red 'F' text
- **Question Mark (?)**: Yellow hexagon (#FFFF99) with blue '?' text
- **Revealed Number**: Light gray hexagon (#EEEEEE) with color-coded number (1-6)
- **Revealed Empty**: Light gray hexagon with no text
- **Bomb**: Red hexagon (#D71A23) with white 'X' (shown only on game over)


## 📝 License

This project is created for educational purposes as part of COMP9001 coursework at the University of Sydney.

## 🎓 Author

Created by zefu0925 for COMP9001 Final Project