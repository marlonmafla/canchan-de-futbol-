#!/usr/bin/env python3
"""
Sistema de Efectos Visuales para Margin Lending 3D
Maneja partículas, efectos de luz, transiciones y animaciones avanzadas
"""

import pygame
import numpy as np
import math
import random
from typing import List, Tuple, Dict, Optional
from dataclasses import dataclass
from enum import Enum

class ParticleType(Enum):
    """Tipos de partículas"""
    SPARK = "spark"
    SMOKE = "smoke"
    MONEY = "money"
    STAR = "star"
    EXPLOSION = "explosion"
    TRAIL = "trail"
    GLOW = "glow"
    CONFETTI = "confetti"

@dataclass
class Particle:
    """Clase para partículas individuales"""
    x: float
    y: float
    z: float
    vx: float
    vy: float
    vz: float
    life: float
    max_life: float
    size: float
    color: Tuple[int, int, int]
    alpha: int
    particle_type: ParticleType
    rotation: float = 0.0
    rotation_speed: float = 0.0
    gravity: float = 0.0
    fade_rate: float = 1.0

class EffectType(Enum):
    """Tipos de efectos"""
    TRADE_SUCCESS = "trade_success"
    TRADE_FAIL = "trade_fail"
    CAMERA_SHAKE = "camera_shake"
    SCREEN_FLASH = "screen_flash"
    PROFIT_EXPLOSION = "profit_explosion"
    LOSS_SMOKE = "loss_smoke"
    MESSI_MAGIC = "messi_magic"
    MARKET_PULSE = "market_pulse"
    TRANSITION = "transition"

class ParticleSystem:
    """Sistema de partículas avanzado"""
    
    def __init__(self):
        self.particles: List[Particle] = []
        self.max_particles = 1000
        self.gravity = 0.1
        
    def add_particle(self, x: float, y: float, z: float = 0,
                    vx: float = 0, vy: float = 0, vz: float = 0,
                    life: float = 60, size: float = 3,
                    color: Tuple[int, int, int] = (255, 255, 255),
                    particle_type: ParticleType = ParticleType.SPARK,
                    **kwargs):
        """Añade una nueva partícula"""
        if len(self.particles) >= self.max_particles:
            return
        
        particle = Particle(
            x=x, y=y, z=z,
            vx=vx, vy=vy, vz=vz,
            life=life, max_life=life,
            size=size, color=color,
            alpha=255, particle_type=particle_type,
            **kwargs
        )
        
        self.particles.append(particle)
    
    def create_explosion(self, x: float, y: float, count: int = 20,
                        color: Tuple[int, int, int] = (255, 200, 0)):
        """Crea una explosión de partículas"""
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 8)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            
            self.add_particle(
                x=x + random.uniform(-10, 10),
                y=y + random.uniform(-10, 10),
                vx=vx, vy=vy,
                life=random.uniform(30, 90),
                size=random.uniform(2, 6),
                color=color,
                particle_type=ParticleType.EXPLOSION,
                gravity=random.uniform(0.05, 0.15)
            )
    
    def create_money_rain(self, x: float, y: float, count: int = 15):
        """Crea lluvia de dinero"""
        for _ in range(count):
            self.add_particle(
                x=x + random.uniform(-50, 50),
                y=y - random.uniform(0, 100),
                vx=random.uniform(-1, 1),
                vy=random.uniform(1, 3),
                life=random.uniform(120, 180),
                size=random.uniform(8, 12),
                color=(0, 255, 0),
                particle_type=ParticleType.MONEY,
                rotation_speed=random.uniform(-5, 5),
                gravity=0.02
            )
    
    def create_confetti(self, x: float, y: float, count: int = 30):
        """Crea confeti colorido"""
        colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), 
                 (255, 255, 0), (255, 0, 255), (0, 255, 255)]
        
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(3, 10)
            
            self.add_particle(
                x=x, y=y,
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed - 2,
                life=random.uniform(60, 120),
                size=random.uniform(3, 8),
                color=random.choice(colors),
                particle_type=ParticleType.CONFETTI,
                rotation_speed=random.uniform(-10, 10),
                gravity=0.1
            )
    
    def create_trail(self, x: float, y: float, prev_x: float, prev_y: float,
                    color: Tuple[int, int, int] = (255, 255, 255)):
        """Crea estela de movimiento"""
        distance = math.sqrt((x - prev_x)**2 + (y - prev_y)**2)
        if distance > 5:
            for i in range(int(distance // 3)):
                t = i / max(1, distance // 3)
                trail_x = prev_x + (x - prev_x) * t
                trail_y = prev_y + (y - prev_y) * t
                
                self.add_particle(
                    x=trail_x + random.uniform(-2, 2),
                    y=trail_y + random.uniform(-2, 2),
                    vx=random.uniform(-0.5, 0.5),
                    vy=random.uniform(-0.5, 0.5),
                    life=random.uniform(10, 30),
                    size=random.uniform(1, 3),
                    color=color,
                    particle_type=ParticleType.TRAIL,
                    fade_rate=2.0
                )
    
    def update(self):
        """Actualiza todas las partículas"""
        for particle in self.particles[:]:
            # Actualizar posición
            particle.x += particle.vx
            particle.y += particle.vy
            particle.z += particle.vz
            
            # Aplicar gravedad
            particle.vy += particle.gravity
            
            # Actualizar rotación
            particle.rotation += particle.rotation_speed
            
            # Reducir vida
            particle.life -= particle.fade_rate
            
            # Actualizar alpha basado en vida
            life_ratio = particle.life / particle.max_life
            particle.alpha = max(0, int(255 * life_ratio))
            
            # Efectos específicos por tipo
            if particle.particle_type == ParticleType.SMOKE:
                particle.size += 0.1
                particle.vx *= 0.98
                particle.vy *= 0.98
            elif particle.particle_type == ParticleType.GLOW:
                particle.size = particle.size * (0.5 + 0.5 * math.sin(particle.life * 0.1))
            
            # Remover partículas muertas
            if particle.life <= 0 or particle.alpha <= 0:
                self.particles.remove(particle)
    
    def render(self, screen: pygame.Surface, camera_offset: Tuple[int, int] = (0, 0)):
        """Renderiza todas las partículas"""
        for particle in self.particles:
            if particle.alpha <= 0:
                continue
            
            # Calcular posición en pantalla
            screen_x = int(particle.x - camera_offset[0])
            screen_y = int(particle.y - camera_offset[1])
            
            # Verificar si está en pantalla
            if (screen_x < -50 or screen_x > screen.get_width() + 50 or
                screen_y < -50 or screen_y > screen.get_height() + 50):
                continue
            
            # Crear superficie con alpha
            particle_surface = pygame.Surface((particle.size * 2, particle.size * 2), pygame.SRCALPHA)
            
            # Renderizar según tipo
            if particle.particle_type == ParticleType.MONEY:
                self._render_money_particle(particle_surface, particle)
            elif particle.particle_type == ParticleType.STAR:
                self._render_star_particle(particle_surface, particle)
            elif particle.particle_type == ParticleType.GLOW:
                self._render_glow_particle(particle_surface, particle)
            else:
                # Partícula básica (círculo)
                color_with_alpha = (*particle.color, particle.alpha)
                pygame.draw.circle(particle_surface, color_with_alpha,
                                 (int(particle.size), int(particle.size)),
                                 int(particle.size))
            
            # Aplicar rotación si es necesaria
            if particle.rotation != 0:
                particle_surface = pygame.transform.rotate(particle_surface, particle.rotation)
            
            # Dibujar en pantalla
            rect = particle_surface.get_rect(center=(screen_x, screen_y))
            screen.blit(particle_surface, rect)
    
    def _render_money_particle(self, surface: pygame.Surface, particle: Particle):
        """Renderiza partícula de dinero"""
        size = int(particle.size)
        color_with_alpha = (*particle.color, particle.alpha)
        
        # Dibujar símbolo de dólar simplificado
        pygame.draw.rect(surface, color_with_alpha, 
                        (size//2, size//4, size, size//2))
        pygame.draw.rect(surface, color_with_alpha,
                        (size//4, size//2, size + size//2, size//4))
    
    def _render_star_particle(self, surface: pygame.Surface, particle: Particle):
        """Renderiza partícula de estrella"""
        size = int(particle.size)
        color_with_alpha = (*particle.color, particle.alpha)
        center = (size, size)
        
        # Dibujar estrella de 5 puntas
        points = []
        for i in range(10):
            angle = i * math.pi / 5
            radius = size if i % 2 == 0 else size // 2
            x = center[0] + radius * math.cos(angle)
            y = center[1] + radius * math.sin(angle)
            points.append((x, y))
        
        if len(points) >= 3:
            pygame.draw.polygon(surface, color_with_alpha, points)
    
    def _render_glow_particle(self, surface: pygame.Surface, particle: Particle):
        """Renderiza partícula con efecto de brillo"""
        size = int(particle.size)
        color_with_alpha = (*particle.color, particle.alpha // 3)
        
        # Múltiples círculos para efecto de brillo
        for i in range(3):
            radius = size - i * 2
            if radius > 0:
                alpha = particle.alpha // (i + 1)
                glow_color = (*particle.color, alpha)
                pygame.draw.circle(surface, glow_color,
                                 (size, size), radius)
    
    def clear(self):
        """Limpia todas las partículas"""
        self.particles.clear()

class ScreenEffects:
    """Efectos de pantalla completa"""
    
    def __init__(self, screen_size: Tuple[int, int]):
        self.screen_size = screen_size
        self.effects: Dict[str, Dict] = {}
        self.shake_offset = [0, 0]
        self.flash_alpha = 0
        self.flash_color = (255, 255, 255)
        
    def add_screen_shake(self, intensity: float = 10, duration: int = 30):
        """Añade efecto de temblor de pantalla"""
        self.effects['shake'] = {
            'intensity': intensity,
            'duration': duration,
            'timer': duration
        }
    
    def add_screen_flash(self, color: Tuple[int, int, int] = (255, 255, 255),
                        intensity: int = 128, duration: int = 20):
        """Añade flash de pantalla"""
        self.effects['flash'] = {
            'color': color,
            'intensity': intensity,
            'duration': duration,
            'timer': duration
        }
    
    def add_fade_transition(self, fade_in: bool = True, duration: int = 60,
                           color: Tuple[int, int, int] = (0, 0, 0)):
        """Añade transición de fade"""
        self.effects['fade'] = {
            'fade_in': fade_in,
            'duration': duration,
            'timer': duration,
            'color': color
        }
    
    def update(self):
        """Actualiza todos los efectos de pantalla"""
        # Actualizar temblor
        if 'shake' in self.effects:
            shake = self.effects['shake']
            if shake['timer'] > 0:
                intensity = shake['intensity'] * (shake['timer'] / shake['duration'])
                self.shake_offset[0] = random.uniform(-intensity, intensity)
                self.shake_offset[1] = random.uniform(-intensity, intensity)
                shake['timer'] -= 1
            else:
                self.shake_offset = [0, 0]
                del self.effects['shake']
        
        # Actualizar flash
        if 'flash' in self.effects:
            flash = self.effects['flash']
            if flash['timer'] > 0:
                progress = flash['timer'] / flash['duration']
                self.flash_alpha = int(flash['intensity'] * progress)
                self.flash_color = flash['color']
                flash['timer'] -= 1
            else:
                self.flash_alpha = 0
                del self.effects['flash']
        
        # Actualizar fade
        if 'fade' in self.effects:
            fade = self.effects['fade']
            if fade['timer'] > 0:
                fade['timer'] -= 1
            else:
                del self.effects['fade']
    
    def render(self, screen: pygame.Surface):
        """Renderiza efectos de pantalla"""
        # Renderizar flash
        if self.flash_alpha > 0:
            flash_surface = pygame.Surface(self.screen_size, pygame.SRCALPHA)
            flash_surface.fill((*self.flash_color, self.flash_alpha))
            screen.blit(flash_surface, (0, 0))
        
        # Renderizar fade
        if 'fade' in self.effects:
            fade = self.effects['fade']
            progress = 1 - (fade['timer'] / fade['duration'])
            
            if fade['fade_in']:
                alpha = int(255 * (1 - progress))
            else:
                alpha = int(255 * progress)
            
            if alpha > 0:
                fade_surface = pygame.Surface(self.screen_size, pygame.SRCALPHA)
                fade_surface.fill((*fade['color'], alpha))
                screen.blit(fade_surface, (0, 0))
    
    def get_shake_offset(self) -> Tuple[int, int]:
        """Obtiene el offset actual del temblor"""
        return (int(self.shake_offset[0]), int(self.shake_offset[1]))
    
    def is_effect_active(self, effect_name: str) -> bool:
        """Verifica si un efecto está activo"""
        return effect_name in self.effects

class EffectsManager:
    """Gestor principal de efectos"""
    
    def __init__(self, screen_size: Tuple[int, int]):
        self.particle_system = ParticleSystem()
        self.screen_effects = ScreenEffects(screen_size)
        self.active_effects: Dict[str, Dict] = {}
        
    def trigger_effect(self, effect_type: EffectType, x: float = 0, y: float = 0,
                      intensity: float = 1.0, **kwargs):
        """Dispara un efecto específico"""
        if effect_type == EffectType.TRADE_SUCCESS:
            self._trigger_trade_success(x, y, intensity, **kwargs)
        elif effect_type == EffectType.TRADE_FAIL:
            self._trigger_trade_fail(x, y, intensity, **kwargs)
        elif effect_type == EffectType.PROFIT_EXPLOSION:
            self._trigger_profit_explosion(x, y, intensity, **kwargs)
        elif effect_type == EffectType.LOSS_SMOKE:
            self._trigger_loss_smoke(x, y, intensity, **kwargs)
        elif effect_type == EffectType.MESSI_MAGIC:
            self._trigger_messi_magic(x, y, intensity, **kwargs)
        elif effect_type == EffectType.CAMERA_SHAKE:
            self.screen_effects.add_screen_shake(intensity * 15, int(30 * intensity))
        elif effect_type == EffectType.SCREEN_FLASH:
            color = kwargs.get('color', (255, 255, 255))
            self.screen_effects.add_screen_flash(color, int(128 * intensity))
    
    def _trigger_trade_success(self, x: float, y: float, intensity: float, **kwargs):
        """Efecto de trade exitoso"""
        # Explosión de partículas verdes
        self.particle_system.create_explosion(x, y, int(15 * intensity), (0, 255, 0))
        # Lluvia de dinero
        self.particle_system.create_money_rain(x, y, int(10 * intensity))
        # Flash verde suave
        self.screen_effects.add_screen_flash((0, 255, 0), int(64 * intensity))
    
    def _trigger_trade_fail(self, x: float, y: float, intensity: float, **kwargs):
        """Efecto de trade fallido"""
        # Explosión roja
        self.particle_system.create_explosion(x, y, int(10 * intensity), (255, 0, 0))
        # Humo
        for _ in range(int(8 * intensity)):
            self.particle_system.add_particle(
                x=x + random.uniform(-20, 20),
                y=y + random.uniform(-10, 10),
                vx=random.uniform(-1, 1),
                vy=random.uniform(-2, 0),
                life=random.uniform(60, 120),
                size=random.uniform(5, 10),
                color=(100, 100, 100),
                particle_type=ParticleType.SMOKE,
                gravity=-0.02
            )
        # Temblor de pantalla
        self.screen_effects.add_screen_shake(intensity * 8, int(20 * intensity))
    
    def _trigger_profit_explosion(self, x: float, y: float, intensity: float, **kwargs):
        """Efecto de gran ganancia"""
        # Confeti
        self.particle_system.create_confetti(x, y, int(25 * intensity))
        # Estrellas doradas
        for _ in range(int(15 * intensity)):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(3, 8)
            self.particle_system.add_particle(
                x=x, y=y,
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed,
                life=random.uniform(90, 150),
                size=random.uniform(4, 8),
                color=(255, 215, 0),
                particle_type=ParticleType.STAR,
                rotation_speed=random.uniform(-5, 5)
            )
        # Flash dorado
        self.screen_effects.add_screen_flash((255, 215, 0), int(100 * intensity))
    
    def _trigger_loss_smoke(self, x: float, y: float, intensity: float, **kwargs):
        """Efecto de pérdida con humo"""
        for _ in range(int(12 * intensity)):
            self.particle_system.add_particle(
                x=x + random.uniform(-30, 30),
                y=y + random.uniform(-20, 20),
                vx=random.uniform(-0.5, 0.5),
                vy=random.uniform(-3, -1),
                life=random.uniform(120, 200),
                size=random.uniform(8, 15),
                color=(80, 80, 80),
                particle_type=ParticleType.SMOKE,
                gravity=-0.01
            )
    
    def _trigger_messi_magic(self, x: float, y: float, intensity: float, **kwargs):
        """Efecto mágico de Messi"""
        # Partículas brillantes en círculo
        for i in range(int(20 * intensity)):
            angle = (i / (20 * intensity)) * 2 * math.pi
            radius = 50 * intensity
            px = x + math.cos(angle) * radius
            py = y + math.sin(angle) * radius
            
            self.particle_system.add_particle(
                x=px, y=py,
                vx=math.cos(angle) * 2,
                vy=math.sin(angle) * 2,
                life=random.uniform(60, 120),
                size=random.uniform(3, 6),
                color=(0, 191, 255),  # Azul Argentina
                particle_type=ParticleType.GLOW
            )
        
        # Flash azul suave
        self.screen_effects.add_screen_flash((0, 191, 255), int(80 * intensity))
    
    def update(self):
        """Actualiza todos los sistemas de efectos"""
        self.particle_system.update()
        self.screen_effects.update()
    
    def render(self, screen: pygame.Surface, camera_offset: Tuple[int, int] = (0, 0)):
        """Renderiza todos los efectos"""
        # Aplicar offset de temblor
        shake_offset = self.screen_effects.get_shake_offset()
        total_offset = (camera_offset[0] + shake_offset[0], 
                       camera_offset[1] + shake_offset[1])
        
        # Renderizar partículas
        self.particle_system.render(screen, total_offset)
        
        # Renderizar efectos de pantalla
        self.screen_effects.render(screen)
    
    def clear_all_effects(self):
        """Limpia todos los efectos activos"""
        self.particle_system.clear()
        self.screen_effects.effects.clear()
        self.active_effects.clear()
    
    def get_particle_count(self) -> int:
        """Obtiene el número actual de partículas"""
        return len(self.particle_system.particles)
    
    def set_max_particles(self, max_particles: int):
        """Establece el máximo número de partículas"""
        self.particle_system.max_particles = max_particles

# Instancia global del gestor de efectos
effects_manager = None

def get_effects_manager(screen_size: Tuple[int, int] = (1400, 900)) -> EffectsManager:
    """Obtiene la instancia global del gestor de efectos"""
    global effects_manager
    if effects_manager is None:
        effects_manager = EffectsManager(screen_size)
    return effects_manager