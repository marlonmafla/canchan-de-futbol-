#!/usr/bin/env python3
"""
Margin Lending 3D - Proyecto Final con Messi como Guía
Un simulador interactivo de margin lending con gráficos 3D y Messi como asistente virtual.
"""

import pygame
import numpy as np
import math
import random
import json
import time
from datetime import datetime
from typing import List, Tuple, Dict, Optional
# import yfinance as yf  # Comentado temporalmente
import threading
from dataclasses import dataclass
from enum import Enum

# Importar módulos del proyecto
from config import get_config_manager, ConfigManager
from audio_manager import get_audio_manager, AudioManager
from football_field import FootballField
from effects import get_effects_manager, EffectsManager, EffectType

# Inicializar pygame
pygame.init()
pygame.mixer.init()

# Constantes del juego
WINDOW_WIDTH = 1400
WINDOW_HEIGHT = 900
FPS = 60
BACKGROUND_COLOR = (10, 15, 35)
PRIMARY_COLOR = (0, 255, 136)
SECONDARY_COLOR = (42, 82, 152)
ACCENT_COLOR = (255, 170, 0)
DANGER_COLOR = (255, 68, 68)

class GameState(Enum):
    MENU = "menu"
    PLAYING = "playing"
    PAUSED = "paused"
    SETTINGS = "settings"

@dataclass
class Vector3D:
    x: float
    y: float
    z: float
    
    def __add__(self, other):
        return Vector3D(self.x + other.x, self.y + other.y, self.z + other.z)
    
    def __mul__(self, scalar):
        return Vector3D(self.x * scalar, self.y * scalar, self.z * scalar)
    
    def normalize(self):
        try:
            length = math.sqrt(self.x**2 + self.y**2 + self.z**2)
            if length > 0:
                return Vector3D(self.x/length, self.y/length, self.z/length)
            return Vector3D(0, 0, 0)
        except (ValueError, OverflowError):
            return Vector3D(0, 0, 0)

@dataclass
class MarketData:
    symbol: str
    price: float
    change: float
    volume: int
    timestamp: datetime

class Camera3D:
    """Sistema de cámara 3D con controles de movimiento"""
    
    def __init__(self, field_bounds=None):
        self.position = Vector3D(0, -30, 5)  # Posición inicial en la cancha
        self.rotation = Vector3D(0, 0, 0)    # Rotación (pitch, yaw, roll)
        self.fov = 60
        self.near = 1
        self.far = 1000
        self.speed = 2.0
        self.rotation_speed = 0.05
        self.smooth_factor = 0.15
        self.field_bounds = field_bounds  # Límites de la cancha
        
        # Para movimiento suave
        self.target_position = Vector3D(0, -30, 5)
        self.target_rotation = Vector3D(0, 0, 0)
        
        # Estado de teclas
        self.keys_pressed = {
            'w': False, 's': False, 'a': False, 'd': False,
            'q': False, 'e': False
        }
        
        # Efecto de shake
        self.shake_intensity = 0
        self.shake_duration = 0
        
    def update(self, keys_pressed):
        """Actualiza la posición y rotación de la cámara"""
        # Movimiento basado en teclas
        move_vector = Vector3D(0, 0, 0)
        
        # Movimiento hacia adelante/atrás
        if keys_pressed[pygame.K_w]:
            move_vector.x += math.cos(self.rotation.y) * self.speed
            move_vector.y += math.sin(self.rotation.y) * self.speed
        if keys_pressed[pygame.K_s]:
            move_vector.x -= math.cos(self.rotation.y) * self.speed
            move_vector.y -= math.sin(self.rotation.y) * self.speed
            
        # Movimiento lateral
        if keys_pressed[pygame.K_a]:
            move_vector.x += math.cos(self.rotation.y - math.pi/2) * self.speed
            move_vector.y += math.sin(self.rotation.y - math.pi/2) * self.speed
        if keys_pressed[pygame.K_d]:
            move_vector.x += math.cos(self.rotation.y + math.pi/2) * self.speed
            move_vector.y += math.sin(self.rotation.y + math.pi/2) * self.speed
            
        # Movimiento vertical
        if keys_pressed[pygame.K_q]:
            move_vector.z -= self.speed
        if keys_pressed[pygame.K_e]:
            move_vector.z += self.speed
            
        # Aplicar movimiento con límites de campo
        new_position = self.position + move_vector
        
        # Verificar límites de la cancha si están definidos
        if self.field_bounds:
            min_x, max_x, min_y, max_y = self.field_bounds
            new_position.x = max(min_x, min(max_x, new_position.x))
            new_position.y = max(min_y, min(max_y, new_position.y))
            new_position.z = max(1, min(50, new_position.z))  # Altura entre 1 y 50 metros
            
        self.position = new_position
        
        # Rotación con flechas
        if keys_pressed[pygame.K_LEFT]:
            self.rotation.y -= self.rotation_speed
        if keys_pressed[pygame.K_RIGHT]:
            self.rotation.y += self.rotation_speed
        if keys_pressed[pygame.K_UP]:
            self.rotation.x -= self.rotation_speed
        if keys_pressed[pygame.K_DOWN]:
            self.rotation.x += self.rotation_speed
        
        # Actualizar shake
        if self.shake_duration > 0:
            self.shake_duration -= 1
            if self.shake_duration <= 0:
                self.shake_intensity = 0
        
    def project_3d_to_2d(self, point_3d: Vector3D) -> Tuple[int, int]:
        """Proyecta un punto 3D a coordenadas 2D de pantalla"""
        try:
            # Aplicar rotación de cámara
            cos_x, sin_x = math.cos(math.radians(self.rotation.x)), math.sin(math.radians(self.rotation.x))
            cos_y, sin_y = math.cos(math.radians(self.rotation.y)), math.sin(math.radians(self.rotation.y))
            
            # Trasladar punto relativo a la cámara
            x = point_3d.x - self.position.x
            y = point_3d.y - self.position.y
            z = point_3d.z - self.position.z
            
            # Aplicar rotación Y
            temp_x = x * cos_y - z * sin_y
            temp_z = x * sin_y + z * cos_y
            x, z = temp_x, temp_z
            
            # Aplicar rotación X
            temp_y = y * cos_x - z * sin_x
            temp_z = y * sin_x + z * cos_x
            y, z = temp_y, temp_z
            
            # Proyección perspectiva
            if z <= 0:
                z = 0.1  # Evitar división por cero
                
            factor = 400 / z  # Factor de proyección
            screen_x = int(WINDOW_WIDTH // 2 + x * factor)
            screen_y = int(WINDOW_HEIGHT // 2 - y * factor)
            
            return (screen_x, screen_y)
        except (ValueError, OverflowError, ZeroDivisionError):
            return (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)  # Retornar centro de pantalla en caso de error

class MessiGuide:
    def __init__(self):
        # Posicionar a Messi en el centro de la cancha
        self.position = Vector3D(0, 0, 0)  # Centro de la cancha
        self.animation_time = 0
        self.current_message = "¡Hola! Soy Messi y te guiaré por esta cancha de fútbol mientras aprendes margin lending."
        self.message_timer = 0
        self.message_duration = 5000  # 5 segundos
        
        self.messages = [
            "¡Bienvenido a mi cancha! Como en el fútbol, la estrategia es clave en el trading.",
            "Usa WASD para moverte por la cancha. ¡Explora como yo exploro el campo!",
            "El margin lending es como hacer una jugada arriesgada, ¡pero con recompensas!",
            "Mantén la calma bajo presión. En el trading y en el fútbol, la paciencia gana.",
            "¡Excelente movimiento! Sigues mejorando tus habilidades de navegación.",
            "Recuerda: diversifica tu portafolio como yo diversifico mis jugadas.",
            "¡El timing es todo! Como cuando marco un gol en el momento perfecto.",
            "Usa Q y E para subir y bajar. ¡Mira la cancha desde las alturas!",
            "¡Fantástico! Estás dominando los controles como yo domino el balón.",
            "En el trading, como en el fútbol, cada decisión cuenta. ¡Piensa antes de actuar!"
        ]
        
        self.sprite_frames = self.create_messi_sprites()
        self.current_frame = 0
        self.frame_timer = 0
        
    def create_messi_sprites(self) -> List[pygame.Surface]:
        """Crea sprites animados de Messi"""
        frames = []
        colors = {
            'skin': (244, 194, 161),
            'hair': (139, 69, 19),
            'shirt': (30, 144, 255),
            'shorts': (255, 255, 255),
            'shoes': (0, 0, 0)
        }
        
        for i in range(4):  # 4 frames de animación
            frame = pygame.Surface((80, 120), pygame.SRCALPHA)
            
            # Cabeza
            pygame.draw.circle(frame, colors['skin'], (40, 25), 18)
            
            # Cabello
            pygame.draw.arc(frame, colors['hair'], (22, 7, 36, 25), 0, math.pi, 8)
            
            # Ojos
            pygame.draw.circle(frame, (0, 0, 0), (33, 22), 3)
            pygame.draw.circle(frame, (0, 0, 0), (47, 22), 3)
            pygame.draw.circle(frame, (255, 255, 255), (34, 21), 1)
            pygame.draw.circle(frame, (255, 255, 255), (48, 21), 1)
            
            # Sonrisa
            pygame.draw.arc(frame, (0, 0, 0), (35, 25, 10, 8), 0, math.pi, 2)
            
            # Cuerpo
            body_offset = math.sin(i * math.pi / 2) * 2  # Animación de respiración
            pygame.draw.rect(frame, colors['shirt'], (28, 43 + body_offset, 24, 35))
            
            # Brazos
            arm_swing = math.sin(i * math.pi / 2) * 5
            pygame.draw.rect(frame, colors['skin'], (18 + arm_swing, 48, 8, 25))
            pygame.draw.rect(frame, colors['skin'], (54 - arm_swing, 48, 8, 25))
            
            # Piernas
            leg_offset = math.sin(i * math.pi / 2) * 3
            pygame.draw.rect(frame, colors['shorts'], (30, 78, 8, 20))
            pygame.draw.rect(frame, colors['shorts'], (42, 78, 8, 20))
            pygame.draw.rect(frame, colors['skin'], (30, 98 + leg_offset, 8, 15))
            pygame.draw.rect(frame, colors['skin'], (42, 98 - leg_offset, 8, 15))
            
            # Zapatos
            pygame.draw.rect(frame, colors['shoes'], (28, 113, 12, 6))
            pygame.draw.rect(frame, colors['shoes'], (40, 113, 12, 6))
            
            frames.append(frame)
            
        return frames
    
    def update(self, dt: float, camera_moving: bool):
        self.animation_time += dt
        self.message_timer += dt
        self.frame_timer += dt
        
        # Animación flotante
        self.position.y = 50 + math.sin(self.animation_time * 0.003) * 10
        
        # Cambiar frame de animación
        if self.frame_timer > 200:  # Cambiar cada 200ms
            self.current_frame = (self.current_frame + 1) % len(self.sprite_frames)
            self.frame_timer = 0
        
        # Cambiar mensaje
        if self.message_timer > self.message_duration:
            if camera_moving:
                movement_messages = [
                    "¡Excelente! Te mueves como yo en el campo.",
                    "¡Perfecto control! Sigues mejorando.",
                    "¡Fantástico! Dominas la cámara como yo el balón.",
                    "¡Increíble navegación! Eres un profesional."
                ]
                self.current_message = random.choice(movement_messages)
            else:
                self.current_message = random.choice(self.messages)
            self.message_timer = 0
    
    def render(self, screen: pygame.Surface, camera: Camera3D):
        # Proyectar posición 3D a 2D
        screen_x, screen_y = camera.project_3d_to_2d(self.position)
        
        # Renderizar sprite de Messi
        sprite = self.sprite_frames[self.current_frame]
        sprite_rect = sprite.get_rect(center=(screen_x, screen_y))
        screen.blit(sprite, sprite_rect)
        
        # Renderizar burbuja de diálogo
        self.render_speech_bubble(screen, screen_x + 100, screen_y - 50)
    
    def render_speech_bubble(self, screen: pygame.Surface, x: int, y: int):
        # Configurar fuente
        font = pygame.font.Font(None, 24)
        
        # Dividir mensaje en líneas
        words = self.current_message.split()
        lines = []
        current_line = ""
        max_width = 250
        
        for word in words:
            test_line = current_line + word + " "
            if font.size(test_line)[0] > max_width and current_line:
                lines.append(current_line.strip())
                current_line = word + " "
            else:
                current_line = test_line
        if current_line:
            lines.append(current_line.strip())
        
        # Calcular dimensiones de la burbuja
        bubble_height = len(lines) * 25 + 20
        bubble_width = max_width + 20
        
        # Dibujar burbuja
        bubble_rect = pygame.Rect(x, y, bubble_width, bubble_height)
        pygame.draw.rect(screen, (0, 0, 0, 200), bubble_rect, border_radius=15)
        pygame.draw.rect(screen, PRIMARY_COLOR, bubble_rect, 3, border_radius=15)
        
        # Dibujar cola de la burbuja
        triangle_points = [(x, y + 30), (x - 15, y + 20), (x - 15, y + 40)]
        pygame.draw.polygon(screen, PRIMARY_COLOR, triangle_points)
        
        # Renderizar texto
        for i, line in enumerate(lines):
            text_surface = font.render(line, True, (255, 255, 255))
            screen.blit(text_surface, (x + 10, y + 10 + i * 25))

class TradingFloor:
    def __init__(self):
        self.desks = []
        self.monitors = []
        self.floor_grid = []
        self.market_data = {}
        self.create_trading_environment()
        
    def create_trading_environment(self):
        """Crea el entorno 3D del trading floor"""
        # Crear escritorios de trading
        desk_positions = [
            Vector3D(200, 0, 100),
            Vector3D(-200, 0, 100),
            Vector3D(0, 0, 300),
            Vector3D(400, 0, -100),
            Vector3D(-400, 0, -100),
            Vector3D(200, 0, -300),
            Vector3D(-200, 0, -300)
        ]
        
        for pos in desk_positions:
            self.desks.append({
                'position': pos,
                'size': Vector3D(120, 80, 60),
                'color': (50, 50, 50)
            })
            
            # Agregar monitor a cada escritorio
            monitor_pos = Vector3D(pos.x, pos.y + 50, pos.z)
            self.monitors.append({
                'position': monitor_pos,
                'size': Vector3D(80, 60, 10),
                'color': (20, 20, 20),
                'data': self.generate_market_data()
            })
        
        # Crear grid del piso
        for x in range(-1000, 1001, 100):
            for z in range(-1000, 1001, 100):
                self.floor_grid.append(Vector3D(x, -50, z))
    
    def generate_market_data(self) -> Dict:
        """Genera datos de mercado simulados"""
        symbols = ['AAPL', 'GOOGL', 'MSFT', 'TSLA', 'AMZN', 'META', 'NVDA', 'NFLX']
        symbol = random.choice(symbols)
        
        return {
            'symbol': symbol,
            'price': round(random.uniform(100, 500), 2),
            'change': round(random.uniform(-10, 10), 2),
            'volume': random.randint(1000000, 50000000),
            'chart_data': [random.uniform(90, 110) for _ in range(20)]
        }
    
    def update(self, dt: float):
        """Actualiza los datos del trading floor"""
        # Actualizar datos de mercado cada 2 segundos
        if hasattr(self, 'last_update'):
            if time.time() - self.last_update > 2:
                for monitor in self.monitors:
                    monitor['data'] = self.generate_market_data()
                self.last_update = time.time()
        else:
            self.last_update = time.time()
    
    def render(self, screen: pygame.Surface, camera: Camera3D):
        """Renderiza el trading floor en 3D"""
        # Renderizar grid del piso
        self.render_floor_grid(screen, camera)
        
        # Renderizar escritorios
        for desk in self.desks:
            self.render_desk(screen, camera, desk)
        
        # Renderizar monitores
        for monitor in self.monitors:
            self.render_monitor(screen, camera, monitor)
    
    def render_floor_grid(self, screen: pygame.Surface, camera: Camera3D):
        """Renderiza el grid del piso"""
        grid_color = (0, 100, 50, 100)
        
        for point in self.floor_grid[::4]:  # Renderizar cada 4to punto para performance
            screen_x, screen_y = camera.project_3d_to_2d(point)
            if 0 <= screen_x <= WINDOW_WIDTH and 0 <= screen_y <= WINDOW_HEIGHT:
                pygame.draw.circle(screen, grid_color, (screen_x, screen_y), 2)
    
    def render_desk(self, screen: pygame.Surface, camera: Camera3D, desk: Dict):
        """Renderiza un escritorio en 3D"""
        pos = desk['position']
        size = desk['size']
        
        # Calcular vértices del escritorio
        vertices = [
            Vector3D(pos.x - size.x/2, pos.y, pos.z - size.z/2),
            Vector3D(pos.x + size.x/2, pos.y, pos.z - size.z/2),
            Vector3D(pos.x + size.x/2, pos.y, pos.z + size.z/2),
            Vector3D(pos.x - size.x/2, pos.y, pos.z + size.z/2),
        ]
        
        # Proyectar vértices a 2D
        screen_points = []
        for vertex in vertices:
            screen_x, screen_y = camera.project_3d_to_2d(vertex)
            screen_points.append((screen_x, screen_y))
        
        # Dibujar escritorio
        if len(screen_points) >= 3:
            pygame.draw.polygon(screen, desk['color'], screen_points)
            pygame.draw.polygon(screen, PRIMARY_COLOR, screen_points, 2)
    
    def render_monitor(self, screen: pygame.Surface, camera: Camera3D, monitor: Dict):
        """Renderiza un monitor con datos de mercado"""
        pos = monitor['position']
        screen_x, screen_y = camera.project_3d_to_2d(pos)
        
        # Dibujar monitor
        monitor_rect = pygame.Rect(screen_x - 40, screen_y - 30, 80, 60)
        pygame.draw.rect(screen, (20, 20, 20), monitor_rect)
        pygame.draw.rect(screen, PRIMARY_COLOR, monitor_rect, 2)
        
        # Dibujar datos de mercado
        font = pygame.font.Font(None, 16)
        data = monitor['data']
        
        # Símbolo
        symbol_text = font.render(data['symbol'], True, PRIMARY_COLOR)
        screen.blit(symbol_text, (screen_x - 35, screen_y - 25))
        
        # Precio
        price_color = PRIMARY_COLOR if data['change'] >= 0 else DANGER_COLOR
        price_text = font.render(f"${data['price']}", True, price_color)
        screen.blit(price_text, (screen_x - 35, screen_y - 10))
        
        # Cambio
        change_text = font.render(f"{data['change']:+.2f}", True, price_color)
        screen.blit(change_text, (screen_x - 35, screen_y + 5))

class MarginLendingSystem:
    def __init__(self):
        self.portfolio_value = 125000.0
        self.available_margin = 50000.0
        self.used_margin = 25000.0
        self.positions = []
        self.margin_ratio = 0.5
        self.pnl = 0.0
        
        # Generar posiciones iniciales
        self.generate_initial_positions()
    
    def generate_initial_positions(self):
        """Genera posiciones iniciales para el demo"""
        symbols = ['AAPL', 'GOOGL', 'MSFT', 'TSLA']
        for symbol in symbols:
            position = {
                'symbol': symbol,
                'quantity': random.randint(10, 100),
                'entry_price': random.uniform(100, 400),
                'current_price': 0,
                'pnl': 0,
                'side': random.choice(['LONG', 'SHORT']),
                'margin_used': random.uniform(5000, 15000)
            }
            position['current_price'] = position['entry_price'] + random.uniform(-20, 20)
            position['pnl'] = (position['current_price'] - position['entry_price']) * position['quantity']
            if position['side'] == 'SHORT':
                position['pnl'] *= -1
            
            self.positions.append(position)
    
    def update_positions(self):
        """Actualiza las posiciones con movimientos de mercado simulados"""
        for position in self.positions:
            # Simular movimiento de precio
            price_change = random.uniform(-2, 2)
            position['current_price'] += price_change
            
            # Recalcular P&L
            pnl = (position['current_price'] - position['entry_price']) * position['quantity']
            if position['side'] == 'SHORT':
                pnl *= -1
            position['pnl'] = pnl
        
        # Actualizar totales
        self.pnl = sum(pos['pnl'] for pos in self.positions)
        self.portfolio_value = 125000 + self.pnl
    
    def execute_trade(self, symbol: str, side: str, quantity: int):
        """Ejecuta una nueva operación"""
        entry_price = random.uniform(100, 400)
        margin_required = entry_price * quantity * 0.5  # 50% margin
        
        if margin_required <= self.available_margin:
            position = {
                'symbol': symbol,
                'quantity': quantity,
                'entry_price': entry_price,
                'current_price': entry_price,
                'pnl': 0,
                'side': side,
                'margin_used': margin_required
            }
            
            self.positions.append(position)
            self.available_margin -= margin_required
            self.used_margin += margin_required
            return True
        return False
    
    def close_position(self, index: int):
        """Cierra una posición"""
        if 0 <= index < len(self.positions):
            position = self.positions.pop(index)
            self.available_margin += position['margin_used']
            self.used_margin -= position['margin_used']
            return True
        return False

class GameEngine:
    """Motor principal del juego con integración completa de sistemas"""
    
    def __init__(self):
        # Inicializar gestores
        self.config = get_config_manager()
        self.audio = get_audio_manager()
        self.effects = get_effects_manager((WINDOW_WIDTH, WINDOW_HEIGHT))
        
        # Configurar pantalla según configuración
        self.screen_size = (WINDOW_WIDTH, WINDOW_HEIGHT)
        
        if self.config.graphics.fullscreen:
            self.screen = pygame.display.set_mode(self.screen_size, pygame.FULLSCREEN)
        else:
            self.screen = pygame.display.set_mode(self.screen_size)
        
        pygame.display.set_caption("Margin Lending 3D - Con Messi")
        
        # Configurar reloj con FPS de configuración
        self.clock = pygame.time.Clock()
        self.fps = self.config.graphics.fps_limit
        
        # Estado del juego
        self.state = GameState.PLAYING
        self.running = True
        self.paused = False
        self.show_menu = False
        self.show_stats = False
        
        # Inicializar componentes del juego
        self.football_field = FootballField()
        field_bounds = self.football_field.get_field_bounds()
        self.camera = Camera3D(field_bounds)
        
        # Cargar posición de cámara guardada
        if self.config.game_save.camera_position:
            pos = self.config.game_save.camera_position
            self.camera.position = Vector3D(pos['x'], pos['y'], pos['z'])
        
        self.messi = MessiGuide()
        self.trading_floor = TradingFloor()
        
        # Sistema de trading con configuración
        self.margin_system = MarginLendingSystem()
        
        # Cargar posiciones guardadas
        if self.config.game_save.positions:
            self.margin_system.positions = self.config.game_save.positions
        
        # Variables de tiempo y estadísticas
        self.start_time = time.time()
        self.last_save_time = time.time()
        self.last_stats_update = time.time()
        
        # UI
        self.font_large = pygame.font.Font(None, 36)
        self.font_medium = pygame.font.Font(None, 24)
        self.font_small = pygame.font.Font(None, 18)
        
        # Timing
        self.last_time = time.time()
        self.camera_was_moving = False
        
        # Control de teclas
        self.keys_pressed = set()
        
        # Inicializar audio
        self.audio.play_music("main_theme")
        self.audio.play_ambient()
        
        # Efectos de inicio
        self.effects.trigger_effect(EffectType.TRANSITION, fade_in=True)
        
        print("🎮 Margin Lending 3D iniciado exitosamente!")
        print(f"📊 Capital inicial: ${self.margin_system.portfolio_value:,.2f}")
        print(f"🎵 Audio: {'Activado' if not self.config.audio.muted else 'Silenciado'}")
        print(f"🎯 Guía de Messi: {'Activada' if self.config.gameplay.messi_guidance else 'Desactivada'}")
        
    def handle_events(self):
        """Maneja eventos del juego"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_SPACE:
                    # Ejecutar trade aleatorio
                    symbols = ['AAPL', 'GOOGL', 'MSFT', 'TSLA', 'AMZN']
                    symbol = random.choice(symbols)
                    side = random.choice(['LONG', 'SHORT'])
                    quantity = random.randint(10, 50)
                    self.margin_system.execute_trade(symbol, side, quantity)
                elif event.key == pygame.K_c:
                    # Cerrar posición aleatoria
                    if self.margin_system.positions:
                        index = random.randint(0, len(self.margin_system.positions) - 1)
                        self.margin_system.close_position(index)
    
    def update(self):
        """Actualiza la lógica del juego"""
        current_time = time.time()
        dt = (current_time - self.last_time) * 1000  # Delta time en milisegundos
        self.last_time = current_time
        
        # Obtener teclas presionadas
        keys_pressed = pygame.key.get_pressed()
        
        # Detectar si la cámara se está moviendo
        camera_moving = any([
            keys_pressed[pygame.K_w], keys_pressed[pygame.K_s],
            keys_pressed[pygame.K_a], keys_pressed[pygame.K_d],
            keys_pressed[pygame.K_q], keys_pressed[pygame.K_e],
            keys_pressed[pygame.K_LEFT], keys_pressed[pygame.K_RIGHT],
            keys_pressed[pygame.K_UP], keys_pressed[pygame.K_DOWN]
        ])
        
        # Actualizar componentes
        self.camera.update(keys_pressed)
        self.messi.update(dt, camera_moving)
        self.trading_floor.update(dt)
        self.margin_system.update_positions()
        
        self.camera_was_moving = camera_moving
    
    def render(self):
        """Renderiza el juego"""
        # Limpiar pantalla con color de cielo
        self.screen.fill((135, 206, 235))  # Color azul cielo
        
        # Renderizar la cancha de fútbol primero (fondo)
        self.football_field.render(self.screen, self.camera)
        
        # Renderizar componentes 3D
        self.trading_floor.render(self.screen, self.camera)
        self.messi.render(self.screen, self.camera)
        
        # Renderizar UI
        self.render_ui()
        
        # Actualizar pantalla
        pygame.display.flip()
    
    def render_ui(self):
        """Renderiza la interfaz de usuario"""
        # Panel de información de cámara
        self.render_camera_info()
        
        # Panel de margin lending
        self.render_margin_panel()
        
        # Controles
        self.render_controls()
        
        # FPS
        fps_text = self.font_small.render(f"FPS: {int(self.clock.get_fps())}", True, PRIMARY_COLOR)
        self.screen.blit(fps_text, (10, 10))
    
    def render_camera_info(self):
        """Renderiza información de la cámara"""
        info_rect = pygame.Rect(10, 40, 300, 120)
        pygame.draw.rect(self.screen, (0, 0, 0, 180), info_rect, border_radius=10)
        pygame.draw.rect(self.screen, PRIMARY_COLOR, info_rect, 2, border_radius=10)
        
        # Título
        title = self.font_medium.render("Posición de Cámara", True, PRIMARY_COLOR)
        self.screen.blit(title, (20, 50))
        
        # Coordenadas
        pos_text = [
            f"X: {self.camera.position.x:.1f}",
            f"Y: {self.camera.position.y:.1f}",
            f"Z: {self.camera.position.z:.1f}",
            f"Rot Y: {self.camera.rotation.y:.1f}°"
        ]
        
        for i, text in enumerate(pos_text):
            rendered = self.font_small.render(text, True, (255, 255, 255))
            self.screen.blit(rendered, (20, 75 + i * 20))
    
    def render_margin_panel(self):
        """Renderiza el panel de margin lending"""
        panel_rect = pygame.Rect(WINDOW_WIDTH - 350, 10, 340, 500)
        pygame.draw.rect(self.screen, (0, 0, 0, 200), panel_rect, border_radius=15)
        pygame.draw.rect(self.screen, PRIMARY_COLOR, panel_rect, 3, border_radius=15)
        
        y_offset = 30
        
        # Título
        title = self.font_large.render("Margin Lending", True, PRIMARY_COLOR)
        self.screen.blit(title, (WINDOW_WIDTH - 330, y_offset))
        y_offset += 50
        
        # Estadísticas del portfolio
        stats = [
            ("Portfolio Total:", f"${self.margin_system.portfolio_value:,.2f}"),
            ("Margen Disponible:", f"${self.margin_system.available_margin:,.2f}"),
            ("Margen Usado:", f"${self.margin_system.used_margin:,.2f}"),
            ("P&L Total:", f"${self.margin_system.pnl:,.2f}"),
            ("Ratio de Margen:", f"{(self.margin_system.used_margin / (self.margin_system.available_margin + self.margin_system.used_margin) * 100):.1f}%")
        ]
        
        for label, value in stats:
            label_text = self.font_small.render(label, True, (200, 200, 200))
            value_color = PRIMARY_COLOR if "P&L" not in label or self.margin_system.pnl >= 0 else DANGER_COLOR
            value_text = self.font_small.render(value, True, value_color)
            
            self.screen.blit(label_text, (WINDOW_WIDTH - 330, y_offset))
            self.screen.blit(value_text, (WINDOW_WIDTH - 150, y_offset))
            y_offset += 25
        
        y_offset += 20
        
        # Posiciones abiertas
        positions_title = self.font_medium.render("Posiciones Abiertas:", True, PRIMARY_COLOR)
        self.screen.blit(positions_title, (WINDOW_WIDTH - 330, y_offset))
        y_offset += 30
        
        for i, position in enumerate(self.margin_system.positions[:8]):  # Mostrar máximo 8 posiciones
            symbol_text = self.font_small.render(f"{position['symbol']} {position['side']}", True, (255, 255, 255))
            pnl_color = PRIMARY_COLOR if position['pnl'] >= 0 else DANGER_COLOR
            pnl_text = self.font_small.render(f"${position['pnl']:,.0f}", True, pnl_color)
            
            self.screen.blit(symbol_text, (WINDOW_WIDTH - 330, y_offset))
            self.screen.blit(pnl_text, (WINDOW_WIDTH - 150, y_offset))
            y_offset += 20
    
    def render_controls(self):
        """Renderiza los controles del juego"""
        controls_rect = pygame.Rect(10, WINDOW_HEIGHT - 120, 400, 110)
        pygame.draw.rect(self.screen, (0, 0, 0, 180), controls_rect, border_radius=10)
        pygame.draw.rect(self.screen, PRIMARY_COLOR, controls_rect, 2, border_radius=10)
        
        # Título
        title = self.font_medium.render("Controles", True, PRIMARY_COLOR)
        self.screen.blit(title, (20, WINDOW_HEIGHT - 110))
        
        # Lista de controles
        controls = [
            "WASD: Mover cámara | Q/E: Subir/Bajar",
            "Flechas: Rotar cámara",
            "ESPACIO: Ejecutar trade aleatorio",
            "C: Cerrar posición | ESC: Salir"
        ]
        
        for i, control in enumerate(controls):
            text = self.font_small.render(control, True, (255, 255, 255))
            self.screen.blit(text, (20, WINDOW_HEIGHT - 85 + i * 18))
    
    def run(self):
        """Bucle principal del juego"""
        print("🚀 Iniciando Margin Lending 3D con Messi...")
        print("📊 Cargando datos de mercado...")
        print("⚽ Messi está listo para guiarte!")
        
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)
        
        pygame.quit()
        print("👋 ¡Gracias por jugar! ¡Hasta la próxima!")

def main():
    """Función principal"""
    try:
        game = GameEngine()
        game.run()
    except Exception as e:
        import traceback
        print(f"❌ Error: {e}")
        print("Traceback completo:")
        traceback.print_exc()
        pygame.quit()

if __name__ == "__main__":
    main()