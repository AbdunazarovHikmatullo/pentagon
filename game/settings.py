from dataclasses import dataclass


@dataclass(frozen=True)
class DisplaySettings:
    caption: str = "Pentagon"
    target_fps: int = 60
    background_color: tuple[int, int, int] = (12, 15, 18)
    grid_color: tuple[int, int, int] = (30, 35, 40)
    selection_color: tuple[int, int, int] = (80, 180, 255)
    minimap_background_color: tuple[int, int, int] = (18, 22, 26)
    minimap_border_color: tuple[int, int, int] = (130, 145, 160)
    minimap_viewport_color: tuple[int, int, int] = (80, 180, 255)
    world_size: tuple[int, int] = (10000, 10000)
    grid_step: int = 120
    zoom_min: float = 0.45
    zoom_max: float = 2.25
    zoom_step: float = 0.15
    default_zoom: float = 1.0
    minimap_size: tuple[int, int] = (240, 180)
    minimap_margin: int = 24
    kingdom_border_color: tuple[int, int, int] = (210, 215, 220)
    kingdom_label_color: tuple[int, int, int] = (235, 238, 240)
    kingdom_economic_base_color: tuple[int, int, int] = (240, 192, 85)
    kingdom_capture_bar_background: tuple[int, int, int] = (45, 45, 45)
    kingdom_base_budget_per_second: float = 28.0
    kingdom_starting_budget_copper: int = 1200
    kingdom_capture_duration: float = 7.0
    enemy_defense_radius: float = 320.0
    enemy_attack_radius: float = 900.0

    # UI / HUD Settings (Glassmorphism)
    hud_glass_bg: tuple[int, int, int, int] = (30, 35, 45, 140)
    hud_glass_border: tuple[int, int, int, int] = (200, 210, 230, 100)
    hud_glass_hover: tuple[int, int, int, int] = (60, 80, 110, 180)
    hud_text_color: tuple[int, int, int] = (245, 248, 250)
    
    # Currency Colors
    color_diamond: tuple[int, int, int] = (0, 240, 255)
    color_gold: tuple[int, int, int] = (255, 215, 0)
    color_silver: tuple[int, int, int] = (192, 192, 192)
    color_copper: tuple[int, int, int] = (205, 127, 50)
