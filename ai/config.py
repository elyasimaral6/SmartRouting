from dataclasses import dataclass, field
from typing import Dict, Tuple, Optional



# Path Configuration

@dataclass(frozen=True)
class PathConfig:
    """Project path settings"""
    BASE_DIR: str = "."
    DATA_DIR: str = "data"
    ASSETS_DIR: str = "assets"
    QTABLE_FILE: str = "qtable.pkl"
    TRAFFIC_FILE: str = "traffic_data.pkl"
    CACHE_DIR: str = "cache"
    MAP_FILE: str = "tehran_map.html"
    ROUTE_MAP_FILE: str = "current_map.html"

    @property
    def qtable_path(self) -> str:
        """Full path to Q-table file"""
        return f"{self.DATA_DIR}/{self.QTABLE_FILE}"

    @property
    def traffic_path(self) -> str:
        """Full path to traffic data file"""
        return f"{self.DATA_DIR}/{self.TRAFFIC_FILE}"

    @property
    def map_path(self) -> str:
        """Full path to map file"""
        return f"{self.ASSETS_DIR}/{self.MAP_FILE}"

    @property
    def route_map_path(self) -> str:
        """Full path to route map file"""
        return f"{self.ASSETS_DIR}/{self.ROUTE_MAP_FILE}"



# Reinforcement Learning Configuration

@dataclass(frozen=True)
class RLConfig:

    # ===== Core Q-Learning Parameters =====
    LEARNING_RATE: float = 0.85
    DISCOUNT_FACTOR: float = 0.95
    EXPLORATION_RATE: float = 0.30
    EXPLORATION_DECAY: float = 0.995
    MIN_EXPLORATION: float = 0.01

    # ===== Training Parameters =====
    EPISODES: int = 500
    MAX_STEPS: int = 300
    CONVERGENCE_THRESHOLD: float = 0.001

    # ===== Subgraph Parameters =====
    SUBGRAPH_RADIUS: int = 2000
    MAX_NODES: int = 1000



# Environment Configuration

@dataclass(frozen=True)
class EnvironmentConfig:
    LOOP_PENALTY: float = -25.0
    DEAD_END_PENALTY: float = -150.0
    INVALID_ACTION_PENALTY: float = -100.0
    MAX_LOOP_COUNT: int = 3



# Reward Configuration

@dataclass(frozen=True)
class RewardConfig:
    GOAL_REWARD: float = 1000.0
    STEP_PENALTY: float = -1.0
    LOOP_PENALTY: float = -25.0
    DEAD_END_PENALTY: float = -150.0

    #  Reward Weights
    DISTANCE_WEIGHT: float = 0.01
    TRAFFIC_WEIGHT: float = 1.5
    TIME_WEIGHT: float = 2.0
    COST_WEIGHT: float = 0.005

    # Traffic Bonus
    LIGHT_TRAFFIC_BONUS: float = 12.0
    MEDIUM_TRAFFIC_BONUS: float = 4.0
    HEAVY_TRAFFIC_PENALTY: float = -15.0



# Traffic Configuration

@dataclass(frozen=True)
class TrafficConfig:

    MIN_SPEED: int = 10                # Minimum speed in km/h
    MAX_SPEED: int = 80                # Maximum speed in km/h
    UPDATE_INTERVAL: int = 15          # Update interval in seconds
    RANDOM_FACTOR: float = 0.15        # Random event factor


    _HIGHWAY_SPEEDS: Dict[str, Tuple[float, int]] = field(default_factory=lambda: {
        "motorway": (0.55, 95),
        "trunk": (0.70, 80),
        "primary": (0.90, 65),
        "secondary": (1.10, 50),
        "tertiary": (1.25, 40),
        "residential": (1.45, 30),
        "service": (1.60, 20),
    })

    @property
    def highway_speeds(self) -> Dict[str, Tuple[float, int]]:
        """Get highway speed mapping"""
        return self._HIGHWAY_SPEEDS


    TRAFFIC_LIGHT: str = "#27ae60"
    TRAFFIC_MEDIUM: str = "#f1c40f"
    TRAFFIC_HEAVY: str = "#e74c3c"




@dataclass(frozen=True)
class UIConfig:



    WINDOW_WIDTH: int = 1500
    WINDOW_HEIGHT: int = 900
    PANEL_WIDTH: int = 380
    MAP_HEIGHT: int = 650


    PRIMARY: str = "#1a2335"
    SECONDARY: str = "#2962a8"
    ACCENT: str = "#3498db"
    BACKGROUND: str = "#ecf0f1"
    CARD: str = "#ffffff"
    TEXT: str = "#2c3e50"
    SHADOW: str = "rgba(0,0,0,0.1)"


    BUTTON_PRIMARY: str = "#2962a8"
    BUTTON_SUCCESS: str = "#27ae60"
    BUTTON_WARNING: str = "#f39c12"
    BUTTON_DANGER: str = "#e74c3c"
    BUTTON_HOVER: str = "#3498db"


    ROUTE_MAIN: str = "#2980b9"
    ROUTE_ALT: str = "#95a5a6"
    ROUTE_RL: str = "#8e44ad"


    FONT_FAMILY: str = "Vazir"
    FONT_SIZE_NORMAL: int = 11
    FONT_SIZE_TITLE: int = 16
    FONT_SIZE_HEADER: int = 20


# Map Configuration

@dataclass(frozen=True)
class MapConfig:
    DEFAULT_LAT: float = 35.7219
    DEFAULT_LON: float = 51.3347
    DEFAULT_ZOOM: int = 12
    ROUTE_ZOOM: int = 14

    START_MARKER_COLOR: str = "green"
    GOAL_MARKER_COLOR: str = "red"
    START_ICON: str = "play"
    GOAL_ICON: str = "stop"

    MAIN_ROUTE_WEIGHT: int = 6
    ALT_ROUTE_WEIGHT: int = 3
    MAIN_ROUTE_OPACITY: float = 0.9
    ALT_ROUTE_OPACITY: float = 0.5


# Analytics Configuration

@dataclass(frozen=True)
class AnalyticsConfig:
    SAVE_HISTORY: bool = True
    MAX_HISTORY: int = 500

    SCORE_LENGTH_WEIGHT: float = 0.35
    SCORE_TIME_WEIGHT: float = 0.30
    SCORE_COST_WEIGHT: float = 0.25
    SCORE_EXECUTION_WEIGHT: float = 0.10


# Search Configuration

@dataclass(frozen=True)
class SearchConfig:
    MAX_RESULTS: int = 15
    MIN_QUERY_LENGTH: int = 1
    CACHE_SEARCH: bool = True


# Singleton Config Instance

class Config:


    _instance: Optional['Config'] = None

    def __new__(cls) -> 'Config':
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self) -> None:
        self.path = PathConfig()
        self.rl = RLConfig()
        self.env = EnvironmentConfig()
        self.reward = RewardConfig()
        self.traffic = TrafficConfig()
        self.ui = UIConfig()
        self.map = MapConfig()
        self.analytics = AnalyticsConfig()
        self.search = SearchConfig()

    def __repr__(self) -> str:
        return f"Config(version=1.0, paths={self.path.BASE_DIR})"


# Global Configuration Instance

config = Config()