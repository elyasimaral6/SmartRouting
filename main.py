import os
import sys
import wx
import wx.html2
import folium
import networkx as nx
import traceback
import pathlib
from typing import Optional, Tuple, List, Dict, Any

from ai.config import config
from ai.traffic import TrafficModel
from routing_engine import RoutingEngine
from analytics import RouteAnalytics
from locations import location_manager

UI = config.ui
MAP = config.map


# Modern dark palette


BG_APP = "#0F1115"
BG_PANEL = "#171A21"
BG_CARD = "#1E222B"
BG_INPUT = "#252A35"
BORDER = "#2C313C"

ACCENT = "#4C8DFF"
ACCENT_DARK = "#2F6FE0"
ACCENT_SOFT = "#213256"

SUCCESS = "#3DDC97"
WARNING = "#F5A623"
ERROR = "#F0546B"

TEXT_PRIMARY = "#F2F4F8"
TEXT_MUTED = "#8B93A7"

FONT_FAMILY = "Vazirmatn"


def font(size, weight=wx.FONTWEIGHT_NORMAL):
    f = wx.Font(size, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, weight)
    f.SetFaceName(FONT_FAMILY)
    return f


def resource_path(relative_path):
    if getattr(sys, 'frozen', False):
        base_path = os.path.join(os.path.dirname(sys.executable), "_internal")
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))

    return os.path.join(base_path, relative_path)


#  header

class GradientHeader(wx.Panel):

    def __init__(self, parent):
        super().__init__(parent, size=(-1, 78))
        self.Bind(wx.EVT_PAINT, self._on_paint)

    def _on_paint(self, event):
        width, height = self.GetSize()
        dc = wx.BufferedPaintDC(self)
        gc = wx.GraphicsContext.Create(dc)

        gradient = gc.CreateLinearGradientBrush(
            0, 0, width, 0,
            wx.Colour(BG_PANEL), wx.Colour("#161B2E")
        )
        gc.SetBrush(gradient)
        gc.DrawRectangle(0, 0, width, height)

        gc.SetPen(wx.Pen(wx.Colour(ACCENT), 2))
        gc.StrokeLine(0, height - 1, width, height - 1)


#  button

class ModernButton(wx.Button):

    def __init__(self, parent, label, bg, hover_bg, fg="#FFFFFF"):
        super().__init__(parent, label=label, style=wx.BORDER_NONE)

        self._bg = bg
        self._hover_bg = hover_bg
        self._fg = fg

        self.SetBackgroundColour(wx.Colour(bg))
        self.SetForegroundColour(wx.Colour(fg))
        self.SetFont(font(UI.FONT_SIZE_NORMAL, wx.FONTWEIGHT_BOLD))
        self.SetMinSize((-1, 42))

        self.Bind(wx.EVT_ENTER_WINDOW, self._on_enter)
        self.Bind(wx.EVT_LEAVE_WINDOW, self._on_leave)

    def _on_enter(self, event):
        if self.IsEnabled():
            self.SetBackgroundColour(wx.Colour(self._hover_bg))
            self.Refresh()
        event.Skip()

    def _on_leave(self, event):
        self.SetBackgroundColour(wx.Colour(self._bg))
        self.Refresh()
        event.Skip()


# Section

class SectionCard(wx.Panel):

    def __init__(self, parent, title, accent=ACCENT):
        super().__init__(parent)

        self.SetBackgroundColour(wx.Colour(BG_CARD))

        outer = wx.BoxSizer(wx.VERTICAL)

        header_row = wx.BoxSizer(wx.HORIZONTAL)

        strip = wx.Panel(self, size=(3, 20))
        strip.SetBackgroundColour(wx.Colour(accent))
        header_row.Add(strip, 0, wx.EXPAND | wx.RIGHT, 8)

        title_label = wx.StaticText(self, label=title)
        title_label.SetForegroundColour(wx.Colour(TEXT_PRIMARY))
        title_label.SetFont(font(UI.FONT_SIZE_NORMAL, wx.FONTWEIGHT_BOLD))
        header_row.Add(title_label, 0, wx.ALIGN_CENTER_VERTICAL)

        outer.Add(header_row, 0, wx.ALL, 12)

        self.body = wx.BoxSizer(wx.VERTICAL)
        outer.Add(self.body, 1, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 12)

        self.SetSizer(outer)

    def add(self, widget, proportion=0, flag=wx.EXPAND | wx.BOTTOM, border=8):
        self.body.Add(widget, proportion, flag, border)


class MainFrame(wx.Frame):

    def __init__(self) -> None:
        super().__init__(
            parent=None,
            title="Smart Urban Routing System",
            size=(1440, 880),
            style=wx.DEFAULT_FRAME_STYLE
        )

        self._routing_engine: Optional[RoutingEngine] = None
        self._traffic_model: Optional[TrafficModel] = None
        self._graph: Optional[nx.MultiDiGraph] = None
        self._analytics = RouteAnalytics()

        self._start_location: Optional[Tuple[float, float]] = None
        self._goal_location: Optional[Tuple[float, float]] = None
        self._start_name: str = ""
        self._goal_name: str = ""

        self._current_route: List[int] = []
        self._alternative_routes: List[List[int]] = []
        self._selected_algorithm: str = "Q-Learning"

        self._setup_ui()
        self._setup_menu()
        self._apply_theme()
        self._ensure_engine()
        self._load_initial_map()
        self.Maximize(True)
        self.Bind(wx.EVT_CLOSE, self._on_close)
        self.SetMinSize((1150, 720))

        print("✅ Application initialized successfully")




    def _ensure_engine(self) -> bool:
        if self._routing_engine is not None:
            return True

        try:

            import osmnx as ox

            graph_path = resource_path("data/tehran.graphml")

            if os.path.exists(graph_path):
                self._set_status("📂 Loading Tehran map from file...")
                self._graph = ox.load_graphml(graph_path)
                print(f"✅ Graph loaded: {len(self._graph.nodes)} nodes")
            else:
                wx.MessageBox(
                    "Map file not found!\n"
                     "Please place tehran.graphml in the data folder.",
                     "Error",
    wx.OK | wx.ICON_ERROR
                )
                return False

            self._traffic_model = TrafficModel()
            self._routing_engine = RoutingEngine(self._graph, self._traffic_model)

            self._set_status("✅ Routing engine is ready")
            return True

        except ImportError:
            wx.MessageBox(
            "The osmnx library is required to load the map.\n\n"
            "Please install it:\npip install osmnx",
            "Error",
             wx.OK | wx.ICON_ERROR
             )
            return False


        except Exception as e:

            traceback.print_exc()

            wx.MessageBox(

                f"Error loading routing engine:\n\n{str(e)}",

                "Error",

                wx.OK | wx.ICON_ERROR

            )
            self._set_status(f"⚠️ Error: {str(e)}")
            return False

    # UI Setup

    def _setup_ui(self) -> None:
        root_panel = wx.Panel(self)
        root_panel.SetBackgroundColour(wx.Colour(BG_APP))

        root_sizer = wx.BoxSizer(wx.VERTICAL)

        root_sizer.Add(GradientHeader(root_panel), 0, wx.EXPAND)

        body_panel = wx.Panel(root_panel)
        body_panel.SetBackgroundColour(wx.Colour(BG_APP))

        body_sizer = wx.BoxSizer(wx.HORIZONTAL)

        map_card = wx.Panel(body_panel)
        map_card.SetBackgroundColour(wx.Colour(BG_PANEL))
        map_sizer = wx.BoxSizer(wx.VERTICAL)

        self._map_browser = wx.html2.WebView.New()

        ua_ok = self._map_browser.SetUserAgent("SmartRouting/1.0")

        if not ua_ok:
            raise RuntimeError("Could not set WebView User-Agent")

        if not self._map_browser.Create(map_card):
            raise RuntimeError("Could not initialize WebView")

        map_sizer.Add(self._map_browser, 1, wx.EXPAND | wx.ALL, 3)
        map_card.SetSizer(map_sizer)

        body_sizer.Add(map_card, 1, wx.EXPAND | wx.ALL, 14)

        control_panel = self._create_control_panel(body_panel)
        body_sizer.Add(control_panel, 0, wx.EXPAND | wx.TOP | wx.RIGHT | wx.BOTTOM, 14)

        body_panel.SetSizer(body_sizer)
        root_sizer.Add(body_panel, 1, wx.EXPAND)

        root_panel.SetSizer(root_sizer)

        # Header content overlaid via its own child controls
        self._build_header_content(root_panel.GetChildren()[0])

    def _build_header_content(self, header: wx.Panel) -> None:

        sizer = wx.BoxSizer(wx.HORIZONTAL)

        icon = wx.StaticText(header, label="🚀")
        icon.SetFont(font(22))
        icon.SetForegroundColour(wx.Colour(TEXT_PRIMARY))

        text_col = wx.BoxSizer(wx.VERTICAL)

        title = wx.StaticText(header, label="Smart Urban Routing System")
        title.SetFont(font(UI.FONT_SIZE_HEADER, wx.FONTWEIGHT_BOLD))
        title.SetForegroundColour(wx.Colour(TEXT_PRIMARY))

        subtitle = wx.StaticText(header, label="Intelligent Routing Based on Reinforcement Learning")
        subtitle.SetFont(font(UI.FONT_SIZE_NORMAL))
        subtitle.SetForegroundColour(wx.Colour(TEXT_MUTED))

        text_col.Add(title, 0)
        text_col.Add(subtitle, 0, wx.TOP, 2)

        sizer.AddSpacer(24)
        sizer.Add(icon, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 14)
        sizer.Add(text_col, 0, wx.ALIGN_CENTER_VERTICAL)

        header.SetSizer(sizer)

    def _create_control_panel(self, parent: wx.Panel) -> wx.ScrolledWindow:

        panel = wx.ScrolledWindow(parent, style=wx.VSCROLL)
        panel.SetScrollRate(0, 12)
        panel.SetBackgroundColour(wx.Colour(BG_APP))
        panel.SetMinSize((UI.PANEL_WIDTH + 20, -1))

        sizer = wx.BoxSizer(wx.VERTICAL)

        sizer.Add(self._create_location_section(panel, "📍  Select Starting Point", "start"),
                  0, wx.EXPAND | wx.BOTTOM, 12)

        sizer.Add(self._create_location_section(panel, "🎯  Select Destination", "goal"),
                  0, wx.EXPAND | wx.BOTTOM, 12)

        sizer.Add(self._create_algorithm_selector(panel), 0, wx.EXPAND | wx.BOTTOM, 12)

        sizer.Add(self._create_action_buttons(panel), 0, wx.EXPAND | wx.BOTTOM, 12)

        status_card = wx.Panel(panel)
        status_card.SetBackgroundColour(wx.Colour(BG_CARD))
        status_sizer = wx.BoxSizer(wx.VERTICAL)

        self._status_text = wx.StaticText(status_card, label="✅ Ready for Routing")
        self._status_text.SetFont(font(UI.FONT_SIZE_NORMAL))
        self._status_text.SetForegroundColour(wx.Colour(SUCCESS))
        status_sizer.Add(self._status_text, 0, wx.ALIGN_CENTER | wx.ALL, 14)

        status_card.SetSizer(status_sizer)
        sizer.Add(status_card, 0, wx.EXPAND)

        panel.SetSizer(sizer)
        return panel

    def _create_algorithm_selector(self, parent: wx.Window) -> wx.Panel:

        card = SectionCard(parent, "🎯  Select Algorithm", accent=ACCENT)

        self._algorithm_radio = wx.RadioBox(
            card,
            label="",
            choices=["🚀  Q-Learning", "📍  BFS", "📏  Dijkstra", "⭐  A*"],
            majorDimension=1,
            style=wx.RA_SPECIFY_COLS
        )
        self._algorithm_radio.SetBackgroundColour(wx.Colour(BG_CARD))
        self._algorithm_radio.SetForegroundColour(wx.Colour(TEXT_PRIMARY))
        self._algorithm_radio.SetFont(font(UI.FONT_SIZE_NORMAL))
        self._algorithm_radio.SetSelection(0)

        card.add(self._algorithm_radio, 0, wx.EXPAND)

        return card

    def _create_separator(self, parent: wx.Panel) -> wx.StaticLine:
        sep = wx.StaticLine(parent, style=wx.LI_HORIZONTAL)
        sep.SetForegroundColour(wx.Colour(BORDER))
        return sep

    def _create_location_section(
            self,
            parent: wx.Window,
            label: str,
            prefix: str
    ) -> wx.Panel:

        accent = SUCCESS if prefix == "start" else ERROR
        card = SectionCard(parent, label, accent=accent)

        search = wx.SearchCtrl(card, style=wx.TE_PROCESS_ENTER)
        search.ShowSearchButton(True)
        search.SetHint("Search for a location...")
        search.SetBackgroundColour(wx.Colour(BG_INPUT))
        search.SetForegroundColour(wx.Colour(TEXT_PRIMARY))
        search.SetFont(font(UI.FONT_SIZE_NORMAL))

        if prefix == "start":
            self._start_search = search
            search.Bind(wx.EVT_TEXT, self._on_start_search)
        else:
            self._goal_search = search
            search.Bind(wx.EVT_TEXT, self._on_goal_search)

        card.add(search, 0, wx.EXPAND | wx.BOTTOM, 8)

        list_box = wx.ListBox(card, size=(-1, 90), style=wx.LB_SINGLE)
        list_box.SetBackgroundColour(wx.Colour(BG_INPUT))
        list_box.SetForegroundColour(wx.Colour(TEXT_PRIMARY))
        list_box.SetFont(font(UI.FONT_SIZE_NORMAL))

        if prefix == "start":
            self._start_list = list_box
            list_box.Bind(wx.EVT_LISTBOX, self._on_start_select)
        else:
            self._goal_list = list_box
            list_box.Bind(wx.EVT_LISTBOX, self._on_goal_select)

        card.add(list_box, 0, wx.EXPAND)

        return card

    def _create_action_buttons(self, parent: wx.Window) -> wx.Panel:

        card = SectionCard(parent, "⚡  Operations", accent=ACCENT)

        train_btn = ModernButton(card, "🧠  Train AI Agent", bg="#3A3020", hover_bg="#4A3D28", fg=WARNING)
        train_btn.Bind(wx.EVT_BUTTON, self._on_train_ai)
        self._train_button = train_btn
        card.add(train_btn, 0, wx.EXPAND | wx.BOTTOM, 10)

        route_btn = ModernButton(card, "🛣️  Calculate Best Route", bg=ACCENT, hover_bg=ACCENT_DARK)
        route_btn.Bind(wx.EVT_BUTTON, self._on_calculate_route)
        self._route_button = route_btn
        card.add(route_btn, 0, wx.EXPAND | wx.BOTTOM, 10)

        analytics_btn = ModernButton(card, "📊  Analysis & Comparison", bg="#1F3A2C", hover_bg="#28492F", fg=SUCCESS)
        analytics_btn.Bind(wx.EVT_BUTTON, self._on_show_analytics)
        self._analytics_button = analytics_btn
        card.add(analytics_btn, 0, wx.EXPAND)

        return card


    # Menu Setup

    def _setup_menu(self) -> None:
        menu_bar = wx.MenuBar()


        help_menu = wx.Menu()
        about_item = help_menu.Append(wx.ID_ABOUT, "About")
        self.Bind(wx.EVT_MENU, self._on_about, about_item)
        menu_bar.Append(help_menu, "Help")

        self.SetMenuBar(menu_bar)


    # Theme

    def _apply_theme(self) -> None:

        self.SetBackgroundColour(wx.Colour(BG_APP))

        # ===== Set Icon =====
        try:
            icon_path = resource_path("assets/icon.ico")
            if os.path.exists(icon_path):
                img = wx.Image(icon_path, wx.BITMAP_TYPE_PNG)
                if img.IsOk():
                    img = img.Scale(32, 32, wx.IMAGE_QUALITY_HIGH)
                    bmp = wx.Bitmap(img)
                    icon = wx.Icon()
                    icon.CopyFromBitmap(bmp)
                    self.SetIcon(icon)
                    print("✅ Icon loaded")
        except:
            pass

    # Map Management

    def _load_initial_map(self) -> None:
        try:
            map_obj = folium.Map(
                location=[MAP.DEFAULT_LAT, MAP.DEFAULT_LON],
                zoom_start=MAP.DEFAULT_ZOOM,
                tiles="OpenStreetMap"
            )

            title_html = f"""
            <div style="
                position: fixed;
                top: 20px;
                left: 50%;
                transform: translateX(-50%);
                z-index: 9999;
                background: linear-gradient(135deg, rgba(23,26,33,0.92), rgba(22,27,46,0.92));
                padding: 12px 34px;
                border-radius: 16px;
                color: {TEXT_PRIMARY};
                font-family: Vazir, Tahoma, sans-serif;
                font-size: 18px;
                font-weight: bold;
                box-shadow: 0 4px 20px rgba(0,0,0,0.5);
                border: 1px solid {ACCENT}55;
            ">
                🚀 Smart Urban Routing System
            </div>
            """

            map_obj.get_root().html.add_child(
                folium.Element(title_html)
            )

            legend_html = f"""
            <div style="
                position: fixed;
                bottom: 30px;
                left: 30px;
                z-index: 9999;
                background: rgba(23,26,33,0.92);
                padding: 16px 22px;
                border-radius: 14px;
                color: {TEXT_PRIMARY};
                font-family: Vazir, Tahoma, sans-serif;
                font-size: 12px;
                box-shadow: 0 4px 20px rgba(0,0,0,0.5);
                border: 1px solid {BORDER};
            ">
               <b>📍 Help</b><br>
               <span style="color: {SUCCESS};">●</span> Start Point<br>
               <span style="color: {ERROR};">●</span> Destination<br>
               <span style="color: {ACCENT};">━</span> Main Route<br>
               <span style="color: #6b7280;">━</span> Alternative Route
            </div>
            """

            map_obj.get_root().html.add_child(
                folium.Element(legend_html)
            )


            assets_dir = resource_path("assets")
            os.makedirs(assets_dir, exist_ok=True)

            map_path = os.path.join(
                assets_dir,
                "tehran_map.html"
            )


            map_obj.save(map_path)


            self._map_browser.LoadURL(
                pathlib.Path(map_path).resolve().as_uri()
            )

        except Exception as e:
            self._set_status(
                f"⚠️ Error loading map: {str(e)}"
            )

    def _update_map(
            self,
            route: List[int],
            alternatives: Optional[List[List[int]]] = None
    ) -> None:
        """Update map with route visualization."""
        if not route or not self._routing_engine:
            return

        try:
            coords = self._routing_engine.get_route_coordinates(route)

            if not coords:
                return

            map_obj = folium.Map(
                location=coords[0],
                zoom_start=14,
                tiles="OpenStreetMap"
            )

            folium.Marker(
                coords[0],
                popup="📍 Start Point",
                icon=folium.Icon(color="green", icon="play")
            ).add_to(map_obj)

            folium.Marker(
                coords[-1],
                popup="🎯 Destination",
                icon=folium.Icon(color="red", icon="stop")
            ).add_to(map_obj)

            if alternatives:
                for alt in alternatives:
                    alt_coords = self._routing_engine.get_route_coordinates(alt)
                    if alt_coords and len(alt_coords) > 1:
                        folium.PolyLine(
                            alt_coords,
                            color="#6b7280",
                            weight=2,
                            opacity=0.4,
                            popup="Alternative Route",
                            dash_array="5, 5"
                        ).add_to(map_obj)

            if self._traffic_model and len(route) > 1:
                for i in range(len(route) - 1):
                    node1 = route[i]
                    node2 = route[i + 1]

                    edge_coords = self._routing_engine.get_edge_coordinates(node1, node2)

                    if len(edge_coords) < 2:
                        continue

                    traffic_color = self._routing_engine.get_traffic_color_for_edge(node1, node2)

                    folium.PolyLine(
                        edge_coords,
                        color=traffic_color,
                        weight=5,
                        opacity=0.9
                    ).add_to(map_obj)
            else:
                folium.PolyLine(
                    coords,
                    color=ACCENT,
                    weight=5,
                    opacity=0.9,
                    popup="Main Route"
                ).add_to(map_obj)

            os.makedirs("assets", exist_ok=True)
            path = "assets/current_map.html"
            map_obj.save(path)
            self._map_browser.LoadURL(os.path.abspath(path))



        except Exception as e:
            self._set_status(f"⚠️ Error displaying route: {str(e)}")
            print(f"❌ Map update error: {e}")


    # Location Search Handlers

    def _on_start_search(self, event: wx.CommandEvent) -> None:
        query = self._start_search.GetValue().strip()
        self._update_location_list(self._start_list, query)

    def _on_goal_search(self, event: wx.CommandEvent) -> None:
        query = self._goal_search.GetValue().strip()
        self._update_location_list(self._goal_list, query)

    def _update_location_list(self, list_box: wx.ListBox, query: str) -> None:
        list_box.Clear()

        if len(query) < 2:
            return

        matches = location_manager.search(query)
        for name in matches:
            list_box.Append(name)

    def _on_start_select(self, event: wx.CommandEvent) -> None:
        index = self._start_list.GetSelection()
        if index != wx.NOT_FOUND:
            name = self._start_list.GetString(index)
            self._start_search.SetValue(name)
            self._start_name = name

            coords = location_manager.get_coordinates(name)
            if coords:
                self._start_location = coords
                print(f"✅ START SELECTED: {name} -> {coords}")
                self._set_status(f"✅ Start point selected: {name}")

    def _on_goal_select(self, event: wx.CommandEvent) -> None:
        index = self._goal_list.GetSelection()
        if index != wx.NOT_FOUND:
            name = self._goal_list.GetString(index)
            self._goal_search.SetValue(name)
            self._goal_name = name

            coords = location_manager.get_coordinates(name)
            if coords:
                self._goal_location = coords
                print(f"✅ GOAL SELECTED: {name} -> {coords}")
                self._set_status(f"✅ Destination selected: {name}")


    # Action Handlers

    def _get_nearest_node(self, location: Tuple[float, float]) -> Optional[int]:
        """Get nearest node in graph to location - works without osmnx"""
        if self._graph is None:
            return None

        try:
            lat, lon = location
            print(f"🔍 Finding nearest node to: lat={lat}, lon={lon}")


            try:
                import networkx as nx

                if hasattr(nx, 'nearest_nodes'):
                    node = nx.nearest_nodes(self._graph, lon, lat)
                    print(f"✅ Found node (networkx): {node}")
                    return node
            except:
                pass


            print("🔄 Using manual search...")
            min_node = None
            min_dist = float('inf')


            import random
            nodes_list = list(self._graph.nodes(data=True))


            if len(nodes_list) > 5000:
                nodes_list = random.sample(nodes_list, min(5000, len(nodes_list)))

            for node, data in nodes_list:
                node_lat = data.get('y', 0)
                node_lon = data.get('x', 0)


                dist = ((lat - node_lat) ** 2 + (lon - node_lon) ** 2) ** 0.5

                if dist < min_dist:
                    min_dist = dist
                    min_node = node

            print(f"✅ Found node (manual): {min_node}")
            return min_node

        except Exception as e:
            print(f"❌ Error finding nearest node: {e}")
            return None

    def _get_algorithm_name(self) -> str:

        selection = self._algorithm_radio.GetSelection()
        mapping = {
            0: "Q-Learning",
            1: "BFS",
            2: "Dijkstra",
            3: "A*"
        }
        return mapping.get(selection, "Q-Learning")

    def _on_train_ai(self, event: wx.CommandEvent) -> None:
        if not self._validate_locations():
            return

        if self._routing_engine is None:
            wx.MessageBox("Routing engine is not ready.", "Error", wx.OK | wx.ICON_ERROR)
            return

        try:
            self._set_status("🧠 Training AI agent...")
            self._train_button.Disable()

            start_node = self._get_nearest_node(self._start_location)
            goal_node = self._get_nearest_node(self._goal_location)

            if start_node is None or goal_node is None:
                wx.MessageBox(
                    "Unable to find a route. Please select different locations.",
                    "Error",
                    wx.OK | wx.ICON_ERROR
                )
                self._train_button.Enable()
                return

            self._routing_engine.prepare_ai(start_node, goal_node)
            result = self._routing_engine.train_ai(episodes=200)

            wx.MessageBox(
                f"✅ Training completed successfully!\n\n"
                f"📊 Number of episodes: {result['episodes']}\n"
                f"⏱️ Execution time: {result['execution_time']:.2f} seconds",
                "Success",
                wx.OK | wx.ICON_INFORMATION
            )

            self._set_status("✅ AI agent training completed")

        except Exception as e:
            wx.MessageBox(f"Error during training: {str(e)}", "Error", wx.OK | wx.ICON_ERROR)
            self._set_status(f"⚠️ Error: {str(e)}")
        finally:
            self._train_button.Enable()

    def _on_calculate_route(self, event: wx.CommandEvent) -> None:
        """Handle route calculation button click."""
        if not self._validate_locations():
            return

        if self._routing_engine is None:
            wx.MessageBox("Routing engine is not ready.", "Error", wx.OK | wx.ICON_ERROR)
            return

        try:
            self._set_status("🛣️ Calculating route...")
            self._route_button.Disable()

            start_node = self._get_nearest_node(self._start_location)
            goal_node = self._get_nearest_node(self._goal_location)

            print(f"📍 Start location: {self._start_location}")
            print(f"📍 Goal location: {self._goal_location}")
            print(f"🔢 Start node: {start_node}")
            print(f"🔢 Goal node: {goal_node}")

            if start_node is None or goal_node is None:
                wx.MessageBox(
                    "Unable to find a route. Please select different locations.",
                    "Error",
                    wx.OK | wx.ICON_ERROR
                )
                self._route_button.Enable()
                return

            algo_name = self._get_algorithm_name()

            route = []

            if algo_name == "Q-Learning":
                if self._routing_engine.agent is None:
                    self._routing_engine.prepare_ai(start_node, goal_node)
                route = self._routing_engine.q_learning_route(start_node, goal_node)

            elif algo_name == "BFS":
                route = self._routing_engine.bfs(start_node, goal_node)

            elif algo_name == "Dijkstra":
                route = self._routing_engine.dijkstra(start_node, goal_node)

            else:
                route = self._routing_engine.astar(start_node, goal_node)

            if not route:
                wx.MessageBox(
                    "Unable to find a suitable route.\n"
                     "Please select different locations.",
                     "Result",

                    wx.OK | wx.ICON_INFORMATION
                )
                self._route_button.Enable()
                return

            self._current_route = route

            alternatives = self._routing_engine.get_alternative_routes(
                start_node, goal_node, count=2
            )

            self._update_map(route, alternatives)

            summary = self._routing_engine.route_summary(route)
            length_km = summary['length'] / 1000

            traffic_report = "No data"
            if self._traffic_model is not None:
                try:
                    traffic_report = self._traffic_model.get_route_traffic_summary(
                        route,
                        self._routing_engine.graph
                    )
                except Exception as e:
                    print(f"⚠️ Traffic report error: {e}")
                    traffic_report = "🟡 Traffic data is unavailable"

            wx.MessageBox(
                f"✅ Route found!\n\n"
                f"📍 From: {self._start_name}\n"
                f"🎯 To: {self._goal_name}\n"
                f"📏 Route length: {length_km:.2f} km\n"
                f"⏱️ Travel time: {summary['travel_time']:.1f} minutes\n"
                f"🧠 Algorithm: {algo_name}\n"
                f"🚦 Traffic: {traffic_report}\n"
                f"🔄 Number of nodes: {summary['nodes']}",
                "Routing Results",
                wx.OK | wx.ICON_INFORMATION
            )

            self._set_status(f"✅ Route calculated using the {algo_name} algorithm")

        except Exception as e:
            wx.MessageBox(
                f"Routing error:\n\n{str(e)}",
                "Error",
                wx.OK | wx.ICON_ERROR
            )
            self._set_status(f"⚠️ Error: {str(e)}")
            print(f"❌ Route calculation error: {e}")

        finally:
            self._route_button.Enable()

    def _on_show_analytics(self, event: wx.CommandEvent) -> None:
        if self._routing_engine is None:
            wx.MessageBox("Please calculate a route first.", "Warning", wx.OK | wx.ICON_WARNING)
            return

        try:
            self._set_status("📊 Analyzing...")

            start_node = self._get_nearest_node(self._start_location)
            goal_node = self._get_nearest_node(self._goal_location)

            if start_node is None or goal_node is None:
                wx.MessageBox("Please select a starting point and a destination.", "Warning", wx.OK | wx.ICON_WARNING)
                return

            results = self._routing_engine.compare_routes(start_node, goal_node)

            self._analytics.clear()
            for name, data in results.items():
                if data.get("status") == "success" and data.get("route"):
                    self._analytics.add_result({
                        "algorithm": name,
                        "length": data.get("length", 0),
                        "travel_time": data.get("travel_time", 0),
                        "cost": data.get("cost", 0),
                        "execution_time": data.get("execution_time", 0),
                        "route": data.get("route", []),
                        "success": True
                    })
                else:
                    self._analytics.add_result({
                        "algorithm": name,
                        "length": 0,
                        "travel_time": 0,
                        "cost": 0,
                        "execution_time": 0,
                        "route": [],
                        "success": False
                    })

            report = self._analytics.generate_report()
            best = report.get("best_algorithm", "Unknown")
            best_score = report.get("best_score", 0)

            message = f"📊 Algorithm Analysis & Comparison\n\n"
            message += f"🏆 Best Algorithm: {best}\n"
            message += f"⭐ Score: {best_score:.2f}\n\n"
            message += "━" * 30 + "\n\n"

            table = report.get("comparison_table", [])
            if table:
                for item in table[:4]:
                    length_km = item.get('length', 0) / 1000
                    status = "✅" if item.get('success') else "❌"
                    message += f"{status} {item.get('algorithm', 'Unknown')}\n"
                    if item.get('success'):
                        message += f"   📏 Length: {length_km:.2f} km\n"
                        message += f"   ⏱️ Travel time: {item.get('travel_time', 0):.1f} minutes\n"
                        message += f"   ⭐ Score: {item.get('score', 0):.2f}\n"
                    else:
                        message += f"   ⚠️ No route found\n"
                    message += "\n"
            else:
                message += "⚠️ No data available for comparison.\n"
                message += "Please calculate the routes first.\n"

            dlg = wx.MessageDialog(self, message, "Route Analysis", wx.OK | wx.ICON_INFORMATION)
            dlg.SetOKLabel("OK")
            dlg.ShowModal()
            dlg.Destroy()

            self._set_status("✅ Analysis completed")

        except Exception as e:
            wx.MessageBox(f"Analysis error: {str(e)}", "Error", wx.OK | wx.ICON_ERROR)
            self._set_status(f"⚠️ Error: {str(e)}")
            print(f"❌ Analytics error: {e}")


    # Helper Methods

    def _validate_locations(self) -> bool:
        if not self._start_location:
            wx.MessageBox("Please select a starting point.", "Warning", wx.OK | wx.ICON_WARNING)
            return False

        if not self._goal_location:
            wx.MessageBox("Please select a destination.", "Warning", wx.OK | wx.ICON_WARNING)
            return False

        if self._start_location == self._goal_location:
            wx.MessageBox("The starting point and destination cannot be the same.", "Warning", wx.OK | wx.ICON_WARNING)

            return False

        return True

    def _set_status(self, message: str) -> None:

        if message.startswith("✅"):
            color = SUCCESS
        elif message.startswith("⚠️"):
            color = ERROR
        elif message.startswith(("🌐", "📂", "🧠", "🛣️", "📊", "🔄")):
            color = ACCENT
        else:
            color = TEXT_MUTED

        def apply():
            self._status_text.SetLabel(message)
            self._status_text.SetForegroundColour(wx.Colour(color))
            self._status_text.GetParent().Layout()

        wx.CallAfter(apply)


    # Menu Handlers

    def _on_about(self, event: wx.CommandEvent) -> None:
        wx.MessageBox(
            "🚀 Smart Urban Routing System\n\n"
            "Powered by Reinforcement Learning\n"
            "Final Project for the Computer Associate Degree\n\n"
            "Technologies:\n"
            "• Python 3.12\n"
            "• wxPython\n"
            "• OSMnx / NetworkX\n"
            "• Folium\n"
            "• Q-Learning\n\n"
            "© 2026 - All Rights Reserved",
            "About the Application",
            wx.OK | wx.ICON_INFORMATION
        )

    def _on_close(self, event: wx.CloseEvent) -> None:
        self.Destroy()


class SmartRoutingApp(wx.App):
    def OnInit(self) -> bool:
        self.SetAppName("SmartRouting")
        self.frame = MainFrame()
        self.frame.Show()
        return True


if __name__ == "__main__":
    app = SmartRoutingApp()
    app.MainLoop()