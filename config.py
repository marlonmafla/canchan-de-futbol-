#!/usr/bin/env python3
"""
Sistema de Configuración para Margin Lending 3D
Maneja configuraciones del juego, guardado y carga de datos
"""

import json
import os
from dataclasses import dataclass, asdict
from typing import Dict, Any, Optional
from datetime import datetime

@dataclass
class GraphicsSettings:
    """Configuraciones gráficas"""
    window_width: int = 1400
    window_height: int = 900
    fullscreen: bool = False
    vsync: bool = True
    fps_limit: int = 60
    anti_aliasing: bool = True
    particle_effects: bool = True
    shadow_quality: str = "medium"  # low, medium, high
    texture_quality: str = "high"   # low, medium, high

@dataclass
class AudioSettings:
    """Configuraciones de audio"""
    master_volume: float = 0.7
    music_volume: float = 0.5
    sfx_volume: float = 0.8
    ambient_volume: float = 0.3
    muted: bool = False
    audio_quality: str = "high"  # low, medium, high

@dataclass
class GameplaySettings:
    """Configuraciones de jugabilidad"""
    camera_speed: float = 8.0
    camera_sensitivity: float = 2.0
    smooth_movement: bool = True
    auto_save: bool = True
    auto_save_interval: int = 300  # segundos
    show_fps: bool = True
    show_position: bool = True
    messi_guidance: bool = True
    tutorial_completed: bool = False

@dataclass
class TradingSettings:
    """Configuraciones de trading"""
    initial_capital: float = 125000.0
    max_leverage: float = 10.0
    risk_warning: bool = True
    real_time_data: bool = False
    auto_close_positions: bool = False
    position_size_limit: float = 50000.0
    margin_call_level: float = 0.8

@dataclass
class PlayerStats:
    """Estadísticas del jugador"""
    total_playtime: float = 0.0
    trades_executed: int = 0
    successful_trades: int = 0
    total_pnl: float = 0.0
    best_trade: float = 0.0
    worst_trade: float = 0.0
    distance_traveled: float = 0.0
    messi_interactions: int = 0
    achievements_unlocked: list = None
    
    def __post_init__(self):
        if self.achievements_unlocked is None:
            self.achievements_unlocked = []

@dataclass
class GameSave:
    """Datos de guardado del juego"""
    save_date: str = ""
    player_name: str = "Trader"
    current_capital: float = 125000.0
    positions: list = None
    camera_position: dict = None
    unlocked_features: list = None
    
    def __post_init__(self):
        if self.positions is None:
            self.positions = []
        if self.camera_position is None:
            self.camera_position = {"x": 0, "y": 0, "z": -500}
        if self.unlocked_features is None:
            self.unlocked_features = []

class ConfigManager:
    """Gestor de configuración del juego"""
    
    def __init__(self):
        self.config_dir = os.path.join(os.path.expanduser("~"), ".margin_lending_3d")
        self.config_file = os.path.join(self.config_dir, "config.json")
        self.save_file = os.path.join(self.config_dir, "save_game.json")
        self.stats_file = os.path.join(self.config_dir, "player_stats.json")
        
        # Configuraciones por defecto
        self.graphics = GraphicsSettings()
        self.audio = AudioSettings()
        self.gameplay = GameplaySettings()
        self.trading = TradingSettings()
        self.player_stats = PlayerStats()
        self.game_save = GameSave()
        
        # Crear directorio de configuración si no existe
        self.ensure_config_directory()
        
        # Cargar configuraciones existentes
        self.load_config()
        self.load_player_stats()
        self.load_game_save()
    
    def ensure_config_directory(self):
        """Asegura que el directorio de configuración existe"""
        if not os.path.exists(self.config_dir):
            try:
                os.makedirs(self.config_dir)
                print(f"📁 Directorio de configuración creado: {self.config_dir}")
            except OSError as e:
                print(f"❌ Error creando directorio de configuración: {e}")
    
    def load_config(self) -> bool:
        """Carga la configuración desde archivo"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
                
                # Cargar configuraciones
                if 'graphics' in config_data:
                    self.graphics = GraphicsSettings(**config_data['graphics'])
                if 'audio' in config_data:
                    self.audio = AudioSettings(**config_data['audio'])
                if 'gameplay' in config_data:
                    self.gameplay = GameplaySettings(**config_data['gameplay'])
                if 'trading' in config_data:
                    self.trading = TradingSettings(**config_data['trading'])
                
                print("✅ Configuración cargada exitosamente")
                return True
        except Exception as e:
            print(f"⚠️ Error cargando configuración: {e}")
            print("🔄 Usando configuración por defecto")
        
        return False
    
    def save_config(self) -> bool:
        """Guarda la configuración actual"""
        try:
            config_data = {
                'graphics': asdict(self.graphics),
                'audio': asdict(self.audio),
                'gameplay': asdict(self.gameplay),
                'trading': asdict(self.trading),
                'last_saved': datetime.now().isoformat()
            }
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, indent=2, ensure_ascii=False)
            
            print("💾 Configuración guardada exitosamente")
            return True
        except Exception as e:
            print(f"❌ Error guardando configuración: {e}")
            return False
    
    def load_player_stats(self) -> bool:
        """Carga las estadísticas del jugador"""
        try:
            if os.path.exists(self.stats_file):
                with open(self.stats_file, 'r', encoding='utf-8') as f:
                    stats_data = json.load(f)
                
                self.player_stats = PlayerStats(**stats_data)
                print("📊 Estadísticas del jugador cargadas")
                return True
        except Exception as e:
            print(f"⚠️ Error cargando estadísticas: {e}")
        
        return False
    
    def save_player_stats(self) -> bool:
        """Guarda las estadísticas del jugador"""
        try:
            stats_data = asdict(self.player_stats)
            stats_data['last_updated'] = datetime.now().isoformat()
            
            with open(self.stats_file, 'w', encoding='utf-8') as f:
                json.dump(stats_data, f, indent=2, ensure_ascii=False)
            
            print("📊 Estadísticas guardadas exitosamente")
            return True
        except Exception as e:
            print(f"❌ Error guardando estadísticas: {e}")
            return False
    
    def load_game_save(self) -> bool:
        """Carga el guardado del juego"""
        try:
            if os.path.exists(self.save_file):
                with open(self.save_file, 'r', encoding='utf-8') as f:
                    save_data = json.load(f)
                
                self.game_save = GameSave(**save_data)
                print("🎮 Partida guardada cargada")
                return True
        except Exception as e:
            print(f"⚠️ Error cargando partida: {e}")
        
        return False
    
    def save_game(self, camera_position: Dict[str, float], 
                  current_capital: float, positions: list) -> bool:
        """Guarda el estado actual del juego"""
        try:
            self.game_save.save_date = datetime.now().isoformat()
            self.game_save.camera_position = camera_position
            self.game_save.current_capital = current_capital
            self.game_save.positions = positions
            
            save_data = asdict(self.game_save)
            
            with open(self.save_file, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, indent=2, ensure_ascii=False)
            
            print("💾 Juego guardado exitosamente")
            return True
        except Exception as e:
            print(f"❌ Error guardando juego: {e}")
            return False
    
    def update_player_stats(self, **kwargs):
        """Actualiza estadísticas del jugador"""
        for key, value in kwargs.items():
            if hasattr(self.player_stats, key):
                if key == 'achievements_unlocked' and isinstance(value, str):
                    if value not in self.player_stats.achievements_unlocked:
                        self.player_stats.achievements_unlocked.append(value)
                else:
                    setattr(self.player_stats, key, value)
    
    def get_achievement_progress(self) -> Dict[str, bool]:
        """Obtiene el progreso de logros"""
        achievements = {
            'first_trade': self.player_stats.trades_executed >= 1,
            'profitable_trader': self.player_stats.successful_trades >= 10,
            'big_winner': self.player_stats.best_trade >= 10000,
            'explorer': self.player_stats.distance_traveled >= 10000,
            'messi_fan': self.player_stats.messi_interactions >= 50,
            'veteran_trader': self.player_stats.trades_executed >= 100,
            'millionaire': self.player_stats.total_pnl >= 1000000,
            'marathon_player': self.player_stats.total_playtime >= 3600,  # 1 hora
        }
        
        return achievements
    
    def unlock_achievement(self, achievement_name: str) -> bool:
        """Desbloquea un logro"""
        if achievement_name not in self.player_stats.achievements_unlocked:
            self.player_stats.achievements_unlocked.append(achievement_name)
            print(f"🏆 ¡Logro desbloqueado: {achievement_name}!")
            return True
        return False
    
    def reset_to_defaults(self):
        """Restaura configuración por defecto"""
        self.graphics = GraphicsSettings()
        self.audio = AudioSettings()
        self.gameplay = GameplaySettings()
        self.trading = TradingSettings()
        print("🔄 Configuración restaurada a valores por defecto")
    
    def export_config(self, filename: str) -> bool:
        """Exporta configuración a un archivo específico"""
        try:
            config_data = {
                'graphics': asdict(self.graphics),
                'audio': asdict(self.audio),
                'gameplay': asdict(self.gameplay),
                'trading': asdict(self.trading),
                'export_date': datetime.now().isoformat(),
                'version': '1.0'
            }
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, indent=2, ensure_ascii=False)
            
            print(f"📤 Configuración exportada a: {filename}")
            return True
        except Exception as e:
            print(f"❌ Error exportando configuración: {e}")
            return False
    
    def import_config(self, filename: str) -> bool:
        """Importa configuración desde un archivo específico"""
        try:
            if not os.path.exists(filename):
                print(f"❌ Archivo no encontrado: {filename}")
                return False
            
            with open(filename, 'r', encoding='utf-8') as f:
                config_data = json.load(f)
            
            # Validar versión si existe
            if 'version' in config_data:
                print(f"📥 Importando configuración versión: {config_data['version']}")
            
            # Importar configuraciones
            if 'graphics' in config_data:
                self.graphics = GraphicsSettings(**config_data['graphics'])
            if 'audio' in config_data:
                self.audio = AudioSettings(**config_data['audio'])
            if 'gameplay' in config_data:
                self.gameplay = GameplaySettings(**config_data['gameplay'])
            if 'trading' in config_data:
                self.trading = TradingSettings(**config_data['trading'])
            
            print(f"✅ Configuración importada desde: {filename}")
            return True
        except Exception as e:
            print(f"❌ Error importando configuración: {e}")
            return False
    
    def get_config_summary(self) -> str:
        """Obtiene un resumen de la configuración actual"""
        summary = f"""
🎮 CONFIGURACIÓN ACTUAL:

📺 Gráficos:
   • Resolución: {self.graphics.window_width}x{self.graphics.window_height}
   • Pantalla completa: {'Sí' if self.graphics.fullscreen else 'No'}
   • FPS límite: {self.graphics.fps_limit}
   • Calidad de sombras: {self.graphics.shadow_quality}

🔊 Audio:
   • Volumen maestro: {self.audio.master_volume:.0%}
   • Música: {self.audio.music_volume:.0%}
   • Efectos: {self.audio.sfx_volume:.0%}
   • Silenciado: {'Sí' if self.audio.muted else 'No'}

🎯 Jugabilidad:
   • Velocidad cámara: {self.gameplay.camera_speed}
   • Sensibilidad: {self.gameplay.camera_sensitivity}
   • Movimiento suave: {'Sí' if self.gameplay.smooth_movement else 'No'}
   • Guía de Messi: {'Sí' if self.gameplay.messi_guidance else 'No'}

💰 Trading:
   • Capital inicial: ${self.trading.initial_capital:,.0f}
   • Apalancamiento máx: {self.trading.max_leverage}x
   • Límite posición: ${self.trading.position_size_limit:,.0f}

📊 Estadísticas:
   • Tiempo jugado: {self.player_stats.total_playtime/3600:.1f} horas
   • Trades ejecutados: {self.player_stats.trades_executed}
   • P&L total: ${self.player_stats.total_pnl:,.0f}
   • Logros: {len(self.player_stats.achievements_unlocked)}
        """
        return summary
    
    def cleanup(self):
        """Limpia y guarda configuraciones antes de cerrar"""
        self.save_config()
        self.save_player_stats()
        print("🧹 Configuraciones guardadas y limpieza completada")

# Instancia global del gestor de configuración
config_manager = None

def get_config_manager() -> ConfigManager:
    """Obtiene la instancia global del gestor de configuración"""
    global config_manager
    if config_manager is None:
        config_manager = ConfigManager()
    return config_manager