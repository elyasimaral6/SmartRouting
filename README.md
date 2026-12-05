# SmartRouting â€“ Smart Urban Routing System

A Python-based urban route-finding application designed to explore and compare different pathfinding algorithms using Tehran's road network.

## Features

- Interactive map visualization
- Route calculation using multiple algorithms:
  - A* Search
  - Dijkstra's Algorithm
  - Breadth-First Search (BFS)
  - Q-Learning
- Tehran road network dataset
- Desktop graphical user interface
- Standalone Windows executable

## Technologies

- Python 3.12
- wxPython
- OSMnx
- NetworkX
- Folium
- PyInstaller

## Project Structure

```text
AI_Routing_Project/
â”œâ”€â”€ ai/
â”œâ”€â”€ assets/
â”œâ”€â”€ data/
â”‚   â””â”€â”€ tehran_graph.zip
â”œâ”€â”€ main.py
â”œâ”€â”€ analytics.py
â”œâ”€â”€ locations.py
â”œâ”€â”€ routing_engine.py
â”œâ”€â”€ SmartRouting.spec
â”œâ”€â”€ requirements.txt
â””â”€â”€ README.md
```

## Running from Source

### Requirements

- Python 3.12
- Windows 10 or Windows 11
- Internet connection for online map tiles

### 1. Clone the Repository

```bash
git clone https://github.com/elyasimaral6/SmartRouting.git
cd AI_Routing_Project
```



### 2. Install Dependencies

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

### 3. Prepare the Map Dataset

The Tehran road network dataset is provided as a compressed archive.

Extract `data/tehran_graph.zip` into the `data` directory.

After extraction, make sure this file exists:

```text
data/tehran.graphml
```

### 4. Run the Application

```bash
python main.py
```

## Using the Application

1. Launch SmartRouting.
2. Select your starting point.
3. Select your destination.
4. Choose a routing algorithm:
   - A*
   - Dijkstra
   - BFS
   - Q-Learning
5. Click **Find Route** to calculate and display the route.

## Downloading the Windows Application

A standalone Windows build is available in the GitHub Releases section.

1. Download `SmartRouting.zip` from the latest release.
2. Extract the entire archive.
3. Open the extracted folder.
4. Run `SmartRouting.exe`.

**Important:** Keep the `_internal` directory alongside the executable. Do not move or delete its contents.

The standalone version does not require a separate Python installation.

## Troubleshooting

### The map does not load

- Check your internet connection.
- Make sure your network or firewall is not blocking map tiles.
- Ensure Microsoft Edge WebView2 Runtime is installed.

### The application does not start

- Extract the complete ZIP archive.
- Do not separate `SmartRouting.exe` from its `_internal` directory.
- Make sure you are using Windows 10 or Windows 11.

## License

License information will be added when the project license is selected.

---

**SmartRouting â€“ Exploring Urban Routes Through Intelligent Algorithms.**

