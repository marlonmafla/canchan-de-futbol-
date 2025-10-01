#!/usr/bin/env python3
"""
Sistema de Cancha de Fútbol 3D
Renderiza una cancha de fútbol completa con todos sus elementos
"""

import pygame
import math
import numpy as np
from typing import List, Tuple
from dataclasses import dataclass

@dataclass
class Vector3D:
    x: float
    y: float
    z: float
    
    def __add__(self, other):
        return Vector3D(self.x + other.x, self.y + other.y, self.z + other.z)
    
    def __sub__(self, other):
        return Vector3D(self.x - other.x, self.y - other.y, self.z - other.z)
    
    def __mul__(self, scalar):
        return Vector3D(self.x * scalar, self.y * scalar, self.z * scalar)

class FootballField:
    """Clase para renderizar una cancha de fútbol 3D completa con estadio"""
    
    def __init__(self):
        # Dimensiones oficiales de una cancha de fútbol (en metros)
        self.field_length = 105  # 100-110m permitido
        self.field_width = 68    # 64-75m permitido
        self.goal_width = 7.32
        self.goal_height = 2.44
        self.goal_depth = 2.0
        self.penalty_area_length = 16.5
        self.penalty_area_width = 40.3
        self.goal_area_length = 5.5
        self.goal_area_width = 18.3
        self.center_circle_radius = 9.15
        self.penalty_spot_distance = 11.0
        
        # Dimensiones del estadio
        self.stadium_length = 140  # Campo + espacio extra
        self.stadium_width = 100   # Campo + espacio extra
        self.stand_height = 25     # Altura de las gradas
        self.stand_depth = 15      # Profundidad de las gradas
        self.stand_tiers = 5       # Niveles de gradas
        
        # Elementos adicionales del estadio
        self.banners = []  # Banderines y pancartas
        self.player_tunnel = []  # Túnel de jugadores
        self.benches = []  # Bancos de suplentes
        self.corner_flags = []  # Banderas de esquina
        
        # Iluminación del estadio
        self.stadium_lights = []
        self.light_intensity = 0.8
        self.ambient_light = 0.3
        
        # Colores
        self.grass_color = (34, 139, 34)      # Verde césped
        self.line_color = (255, 255, 255)     # Blanco
        self.goal_color = (200, 200, 200)     # Gris claro
        self.net_color = (240, 240, 240)      # Blanco hueso
        self.corner_flag_color = (255, 255, 0) # Amarillo
        self.stand_color = (100, 100, 120)    # Gris azulado para gradas
        self.fan_colors = [(255, 0, 0), (0, 0, 255), (255, 255, 0), (0, 255, 0)]  # Colores de aficionados
        
        # Elementos de la cancha y estadio
        self.field_lines = []
        self.goals = []
        self.corner_flags = []
        self.stands = []
        self.fans = []
        self.players = []
        self.generate_field_elements()
        self.generate_stadium_elements()
        
    def generate_field_elements(self):
        """Genera todos los elementos de la cancha"""
        self._generate_field_lines()
        self._generate_goals()
        self._generate_corner_flags()
        
    def generate_stadium_elements(self):
        """Genera todos los elementos del estadio"""
        self._generate_stands()
        self._generate_fans()
        self._generate_players()
        self._generate_stadium_lights()
        self._generate_additional_elements()
        
    def _generate_field_lines(self):
        """Genera las líneas de la cancha"""
        half_length = self.field_length / 2
        half_width = self.field_width / 2
        
        # Líneas del perímetro
        self.field_lines.extend([
            # Líneas laterales
            [(-half_length, -half_width, 0), (half_length, -half_width, 0)],
            [(-half_length, half_width, 0), (half_length, half_width, 0)],
            # Líneas de fondo
            [(-half_length, -half_width, 0), (-half_length, half_width, 0)],
            [(half_length, -half_width, 0), (half_length, half_width, 0)],
        ])
        
        # Línea central
        self.field_lines.append([(0, -half_width, 0), (0, half_width, 0)])
        
        # Círculo central
        center_circle = []
        for i in range(64):
            angle = 2 * math.pi * i / 64
            x = self.center_circle_radius * math.cos(angle)
            y = self.center_circle_radius * math.sin(angle)
            center_circle.append((x, y, 0))
        
        # Convertir círculo en líneas
        for i in range(len(center_circle)):
            next_i = (i + 1) % len(center_circle)
            self.field_lines.append([center_circle[i], center_circle[next_i]])
        
        # Áreas de penalti
        penalty_half_width = self.penalty_area_width / 2
        
        # Área de penalti izquierda
        self.field_lines.extend([
            [(-half_length, -penalty_half_width, 0), (-half_length + self.penalty_area_length, -penalty_half_width, 0)],
            [(-half_length + self.penalty_area_length, -penalty_half_width, 0), (-half_length + self.penalty_area_length, penalty_half_width, 0)],
            [(-half_length + self.penalty_area_length, penalty_half_width, 0), (-half_length, penalty_half_width, 0)],
        ])
        
        # Área de penalti derecha
        self.field_lines.extend([
            [(half_length, -penalty_half_width, 0), (half_length - self.penalty_area_length, -penalty_half_width, 0)],
            [(half_length - self.penalty_area_length, -penalty_half_width, 0), (half_length - self.penalty_area_length, penalty_half_width, 0)],
            [(half_length - self.penalty_area_length, penalty_half_width, 0), (half_length, penalty_half_width, 0)],
        ])
        
        # Áreas de meta
        goal_half_width = self.goal_area_width / 2
        
        # Área de meta izquierda
        self.field_lines.extend([
            [(-half_length, -goal_half_width, 0), (-half_length + self.goal_area_length, -goal_half_width, 0)],
            [(-half_length + self.goal_area_length, -goal_half_width, 0), (-half_length + self.goal_area_length, goal_half_width, 0)],
            [(-half_length + self.goal_area_length, goal_half_width, 0), (-half_length, goal_half_width, 0)],
        ])
        
        # Área de meta derecha
        self.field_lines.extend([
            [(half_length, -goal_half_width, 0), (half_length - self.goal_area_length, -goal_half_width, 0)],
            [(half_length - self.goal_area_length, -goal_half_width, 0), (half_length - self.goal_area_length, goal_half_width, 0)],
            [(half_length - self.goal_area_length, goal_half_width, 0), (half_length, goal_half_width, 0)],
        ])
        
        # Arcos de penalti
        penalty_arc_radius = 9.15
        
        # Arco izquierdo
        for i in range(32):
            angle = math.pi * (i / 32 - 0.5)  # De -π/2 a π/2
            try:
                # Validar que el valor esté en el dominio de asin [-1, 1]
                asin_value = penalty_half_width / penalty_arc_radius
                if asin_value > 1:
                    asin_value = 1
                elif asin_value < -1:
                    asin_value = -1
                    
                if abs(angle) <= math.asin(asin_value):
                    continue
            except (ValueError, ZeroDivisionError):
                continue
                
            x = -half_length + self.penalty_spot_distance + penalty_arc_radius * math.cos(angle)
            y = penalty_arc_radius * math.sin(angle)
            if i > 0:
                self.field_lines.append([prev_point, (x, y, 0)])
            prev_point = (x, y, 0)
        
        # Arco derecho
        for i in range(32):
            angle = math.pi * (i / 32 + 0.5)  # De π/2 a 3π/2
            try:
                # Validar que el valor esté en el dominio de asin [-1, 1]
                asin_value = penalty_half_width / penalty_arc_radius
                if asin_value > 1:
                    asin_value = 1
                elif asin_value < -1:
                    asin_value = -1
                    
                if abs(angle - math.pi) <= math.asin(asin_value):
                    continue
            except (ValueError, ZeroDivisionError):
                continue
                
            x = half_length - self.penalty_spot_distance + penalty_arc_radius * math.cos(angle)
            y = penalty_arc_radius * math.sin(angle)
            if i > 0:
                self.field_lines.append([prev_point, (x, y, 0)])
            prev_point = (x, y, 0)
        
        # Puntos de penalti
        self.penalty_spots = [
            (-half_length + self.penalty_spot_distance, 0, 0),
            (half_length - self.penalty_spot_distance, 0, 0)
        ]
        
        # Punto central
        self.center_spot = (0, 0, 0)
        
    def _generate_goals(self):
        """Genera las porterías"""
        half_length = self.field_length / 2
        half_goal_width = self.goal_width / 2
        
        # Portería izquierda
        left_goal = [
            # Postes verticales
            [(-half_length, -half_goal_width, 0), (-half_length, -half_goal_width, self.goal_height)],
            [(-half_length, half_goal_width, 0), (-half_length, half_goal_width, self.goal_height)],
            # Travesaño
            [(-half_length, -half_goal_width, self.goal_height), (-half_length, half_goal_width, self.goal_height)],
            # Estructura trasera
            [(-half_length, -half_goal_width, 0), (-half_length - self.goal_depth, -half_goal_width, 0)],
            [(-half_length, half_goal_width, 0), (-half_length - self.goal_depth, half_goal_width, 0)],
            [(-half_length, -half_goal_width, self.goal_height), (-half_length - self.goal_depth, -half_goal_width, self.goal_height)],
            [(-half_length, half_goal_width, self.goal_height), (-half_length - self.goal_depth, half_goal_width, self.goal_height)],
            # Travesaño trasero
            [(-half_length - self.goal_depth, -half_goal_width, self.goal_height), (-half_length - self.goal_depth, half_goal_width, self.goal_height)],
            # Postes traseros
            [(-half_length - self.goal_depth, -half_goal_width, 0), (-half_length - self.goal_depth, -half_goal_width, self.goal_height)],
            [(-half_length - self.goal_depth, half_goal_width, 0), (-half_length - self.goal_depth, half_goal_width, self.goal_height)],
        ]
        
        # Portería derecha
        right_goal = [
            # Postes verticales
            [(half_length, -half_goal_width, 0), (half_length, -half_goal_width, self.goal_height)],
            [(half_length, half_goal_width, 0), (half_length, half_goal_width, self.goal_height)],
            # Travesaño
            [(half_length, -half_goal_width, self.goal_height), (half_length, half_goal_width, self.goal_height)],
            # Estructura trasera
            [(half_length, -half_goal_width, 0), (half_length + self.goal_depth, -half_goal_width, 0)],
            [(half_length, half_goal_width, 0), (half_length + self.goal_depth, half_goal_width, 0)],
            [(half_length, -half_goal_width, self.goal_height), (half_length + self.goal_depth, -half_goal_width, self.goal_height)],
            [(half_length, half_goal_width, self.goal_height), (half_length + self.goal_depth, half_goal_width, self.goal_height)],
            # Travesaño trasero
            [(half_length + self.goal_depth, -half_goal_width, self.goal_height), (half_length + self.goal_depth, half_goal_width, self.goal_height)],
            # Postes traseros
            [(half_length + self.goal_depth, -half_goal_width, 0), (half_length + self.goal_depth, -half_goal_width, self.goal_height)],
            [(half_length + self.goal_depth, half_goal_width, 0), (half_length + self.goal_depth, half_goal_width, self.goal_height)],
        ]
        
        self.goals = [left_goal, right_goal]
        
    def _generate_corner_flags(self):
        """Genera las banderolas de esquina"""
        half_length = self.field_length / 2
        half_width = self.field_width / 2
        flag_height = 1.5
        
        self.corner_flags = [
            # Esquinas
            [(-half_length, -half_width, 0), (-half_length, -half_width, flag_height)],
            [(-half_length, half_width, 0), (-half_length, half_width, flag_height)],
            [(half_length, -half_width, 0), (half_length, -half_width, flag_height)],
            [(half_length, half_width, 0), (half_length, half_width, flag_height)],
        ]
        
    def project_3d_to_2d(self, point_3d: Tuple[float, float, float], camera_pos: Vector3D, 
                        camera_rotation: Vector3D, screen_width: int, screen_height: int) -> Tuple[int, int]:
        """Proyecta un punto 3D a coordenadas 2D de pantalla"""
        try:
            # Trasladar punto relativo a la cámara
            x, y, z = point_3d
            rel_x = x - camera_pos.x
            rel_y = y - camera_pos.y
            rel_z = z - camera_pos.z
            
            # Aplicar rotación de cámara
            cos_pitch = math.cos(camera_rotation.x)
            sin_pitch = math.sin(camera_rotation.x)
            cos_yaw = math.cos(camera_rotation.y)
            sin_yaw = math.sin(camera_rotation.y)
            
            # Rotación en Y (yaw)
            temp_x = rel_x * cos_yaw - rel_z * sin_yaw
            temp_z = rel_x * sin_yaw + rel_z * cos_yaw
            rel_x = temp_x
            rel_z = temp_z
            
            # Rotación en X (pitch)
            temp_y = rel_y * cos_pitch - rel_z * sin_pitch
            temp_z = rel_y * sin_pitch + rel_z * cos_pitch
            rel_y = temp_y
            rel_z = temp_z
            
            # Proyección perspectiva
            if rel_z <= 0.1:  # Evitar división por cero
                return None
                
            fov = 60  # Campo de visión en grados
            fov_rad = math.radians(fov / 2)
            if fov_rad <= 0 or fov_rad >= math.pi/2:  # Validar FOV
                fov_rad = math.radians(30)  # FOV por defecto
                
            focal_length = screen_width / (2 * math.tan(fov_rad))
            
            screen_x = int(screen_width / 2 + (rel_x * focal_length) / rel_z)
            screen_y = int(screen_height / 2 - (rel_y * focal_length) / rel_z)
            
            return (screen_x, screen_y)
        except (ValueError, ZeroDivisionError, OverflowError) as e:
            # En caso de error matemático, retornar None
            return None
        
    def render(self, screen: pygame.Surface, camera):
        """Renderiza la cancha de fútbol completa con estadio"""
        screen_width, screen_height = screen.get_size()
        
        # Renderizar césped (fondo) con iluminación mejorada
        # Aplicar iluminación ambiental al césped
        lit_grass_color = tuple(int(c * (self.ambient_light + 0.4)) for c in self.grass_color)
        screen.fill(lit_grass_color)
        
        # Renderizar gradas del estadio
        self._render_stands(screen, camera.position, camera.rotation, screen_width, screen_height)
        
        # Renderizar aficionados
        self._render_fans(screen, camera.position, camera.rotation, screen_width, screen_height)
        
        # Renderizar líneas del campo
        self._render_lines(screen, self.field_lines, self.line_color, camera.position, camera.rotation, screen_width, screen_height)
        
        # Renderizar porterías
        for goal in self.goals:
            self._render_lines(screen, goal, self.goal_color, camera.position, camera.rotation, screen_width, screen_height, width=3)
        
        # Renderizar puntos especiales
        self._render_spots(screen, camera.position, camera.rotation, screen_width, screen_height)
        
        # Renderizar jugadores
        self._render_players(screen, camera.position, camera.rotation, screen_width, screen_height)
        
        # Renderizar luces del estadio
        self._render_stadium_lights(screen, camera.position, camera.rotation, screen_width, screen_height)
        
        # Renderizar elementos adicionales
        self._render_additional_elements(screen, camera.position, camera.rotation, screen_width, screen_height)
        
    def _render_lines(self, screen: pygame.Surface, lines: List[List[Tuple[float, float, float]]], 
                     color: Tuple[int, int, int], camera_pos: Vector3D, camera_rotation: Vector3D,
                     screen_width: int, screen_height: int, width: int = 2):
        """Renderiza un conjunto de líneas"""
        for line in lines:
            if len(line) >= 2:
                start_2d = self.project_3d_to_2d(line[0], camera_pos, camera_rotation, screen_width, screen_height)
                end_2d = self.project_3d_to_2d(line[1], camera_pos, camera_rotation, screen_width, screen_height)
                
                if start_2d and end_2d:  # Verificar que ambos puntos sean válidos
                    # Verificar que los puntos estén dentro de la pantalla
                    if (0 <= start_2d[0] <= screen_width and 0 <= start_2d[1] <= screen_height) or \
                       (0 <= end_2d[0] <= screen_width and 0 <= end_2d[1] <= screen_height):
                        try:
                            pygame.draw.line(screen, color, start_2d, end_2d, width)
                        except:
                            pass
    
    def _generate_stadium_lights(self):
        """Genera las luces del estadio"""
        # Luces en las esquinas del estadio
        half_stadium_length = self.stadium_length / 2
        half_stadium_width = self.stadium_width / 2
        light_height = self.stand_height + 10
        
        # 4 torres de iluminación en las esquinas
        light_positions = [
            (-half_stadium_length + 10, -half_stadium_width + 10, light_height),
            (half_stadium_length - 10, -half_stadium_width + 10, light_height),
            (-half_stadium_length + 10, half_stadium_width - 10, light_height),
            (half_stadium_length - 10, half_stadium_width - 10, light_height)
        ]
        
        for pos in light_positions:
            self.stadium_lights.append({
                'position': pos,
                'intensity': self.light_intensity,
                'color': (255, 255, 200),  # Luz blanca cálida
                'radius': 80  # Radio de iluminación
            })
        
        # Luces adicionales en los lados largos
        for side in [-1, 1]:
            y_pos = side * (half_stadium_width - 5)
            for i in range(3):
                x_pos = (i - 1) * 40  # Distribuir a lo largo del campo
                self.stadium_lights.append({
                    'position': (x_pos, y_pos, light_height - 5),
                    'intensity': self.light_intensity * 0.7,
                    'color': (255, 255, 200),
                    'radius': 60
                })
    
    def _render_stadium_lights(self, screen: pygame.Surface, camera_pos: Vector3D, camera_rotation: Vector3D,
                              screen_width: int, screen_height: int):
        """Renderiza las luces del estadio"""
        import time
        current_time = time.time()
        
        for light in self.stadium_lights:
            # Efecto de parpadeo sutil
            flicker = 0.9 + 0.1 * math.sin(current_time * 10 + light['position'][0])
            
            light_2d = self.project_3d_to_2d(light['position'], camera_pos, camera_rotation, screen_width, screen_height)
            if light_2d and 0 <= light_2d[0] <= screen_width and 0 <= light_2d[1] <= screen_height:
                try:
                    # Dibujar halo de luz
                    light_color = tuple(int(c * flicker) for c in light['color'])
                    
                    # Múltiples círculos para efecto de halo
                    for radius in range(8, 2, -1):
                        alpha = int(30 * (8 - radius) / 6 * flicker)
                        halo_surface = pygame.Surface((radius * 4, radius * 4), pygame.SRCALPHA)
                        pygame.draw.circle(halo_surface, (*light_color, alpha), (radius * 2, radius * 2), radius)
                        screen.blit(halo_surface, (light_2d[0] - radius * 2, light_2d[1] - radius * 2))
                    
                    # Núcleo brillante de la luz
                    pygame.draw.circle(screen, light_color, light_2d, 3)
                    pygame.draw.circle(screen, (255, 255, 255), light_2d, 1)
                except:
                    pass
    
    def _generate_additional_elements(self):
        """Genera elementos adicionales del estadio"""
        # Reinicializar corner_flags como lista de diccionarios
        self.corner_flags = []
        corner_positions = [
            (-self.field_length/2, -self.field_width/2, 0),  # Esquina inferior izquierda
            (self.field_length/2, -self.field_width/2, 0),   # Esquina inferior derecha
            (-self.field_length/2, self.field_width/2, 0),   # Esquina superior izquierda
            (self.field_length/2, self.field_width/2, 0)     # Esquina superior derecha
        ]
        
        for pos in corner_positions:
            self.corner_flags.append({
                'base': pos,
                'top': (pos[0], pos[1], 4),
                'color': (255, 255, 0)  # Amarillo
            })
        
        # Bancos de suplentes
        bench_positions = [
            # Banco equipo local
            {'start': (-20, -self.field_width/2 - 8, 0), 'end': (-5, -self.field_width/2 - 8, 0), 'team': 'home'},
            # Banco equipo visitante  
            {'start': (5, -self.field_width/2 - 8, 0), 'end': (20, -self.field_width/2 - 8, 0), 'team': 'away'}
        ]
        
        for bench in bench_positions:
            self.benches.append(bench)
        
        # Túnel de jugadores (entrada al campo)
        tunnel_width = 6
        tunnel_depth = 15
        tunnel_center = (0, -self.field_width/2 - 5, 0)
        
        self.player_tunnel = {
            'entrance': (tunnel_center[0], tunnel_center[1] - tunnel_depth, 0),
            'exit': tunnel_center,
            'width': tunnel_width,
            'height': 8
        }
        
        # Banderines en las gradas
        import random
        for i in range(20):  # 20 banderines distribuidos
            angle = (i / 20) * 2 * math.pi
            radius = self.stadium_width / 2 - 5
            x = radius * math.cos(angle)
            y = radius * math.sin(angle)
            
            self.banners.append({
                'position': (x, y, self.stand_height - 2),
                'color': random.choice([(255, 0, 0), (0, 0, 255), (255, 255, 0), (0, 255, 0)]),
                'text': random.choice(['GOAL!', 'VAMOS!', 'TEAM', 'WIN!'])
            })
    
    def _render_additional_elements(self, screen: pygame.Surface, camera_pos: Vector3D, camera_rotation: Vector3D,
                                   screen_width: int, screen_height: int):
        """Renderiza elementos adicionales del estadio"""
        # Renderizar banderas de esquina
        for flag in self.corner_flags:
            base_2d = self.project_3d_to_2d(flag['base'], camera_pos, camera_rotation, screen_width, screen_height)
            top_2d = self.project_3d_to_2d(flag['top'], camera_pos, camera_rotation, screen_width, screen_height)
            
            if base_2d and top_2d:
                try:
                    # Poste de la bandera
                    pygame.draw.line(screen, (139, 69, 19), base_2d, top_2d, 2)  # Marrón
                    # Bandera
                    flag_end = (top_2d[0] + 15, top_2d[1])
                    pygame.draw.polygon(screen, flag['color'], [top_2d, flag_end, (flag_end[0], flag_end[1] + 8)])
                except:
                    pass
        
        # Renderizar bancos
        for bench in self.benches:
            start_2d = self.project_3d_to_2d(bench['start'], camera_pos, camera_rotation, screen_width, screen_height)
            end_2d = self.project_3d_to_2d(bench['end'], camera_pos, camera_rotation, screen_width, screen_height)
            
            if start_2d and end_2d:
                try:
                    bench_color = (0, 100, 200) if bench['team'] == 'home' else (200, 0, 0)
                    pygame.draw.line(screen, bench_color, start_2d, end_2d, 8)
                    # Respaldo del banco
                    back_start = (start_2d[0], start_2d[1] - 5)
                    back_end = (end_2d[0], end_2d[1] - 5)
                    pygame.draw.line(screen, bench_color, back_start, back_end, 4)
                except:
                    pass
        
        # Renderizar túnel de jugadores
        if self.player_tunnel:
            entrance_2d = self.project_3d_to_2d(self.player_tunnel['entrance'], camera_pos, camera_rotation, screen_width, screen_height)
            exit_2d = self.project_3d_to_2d(self.player_tunnel['exit'], camera_pos, camera_rotation, screen_width, screen_height)
            
            if entrance_2d and exit_2d:
                try:
                    # Túnel principal
                    pygame.draw.line(screen, (100, 100, 100), entrance_2d, exit_2d, 12)
                    # Bordes del túnel
                    pygame.draw.line(screen, (50, 50, 50), entrance_2d, exit_2d, 2)
                except:
                    pass
        
        # Renderizar banderines
        for banner in self.banners:
            banner_2d = self.project_3d_to_2d(banner['position'], camera_pos, camera_rotation, screen_width, screen_height)
            if banner_2d and 0 <= banner_2d[0] <= screen_width and 0 <= banner_2d[1] <= screen_height:
                try:
                    # Banderín como rectángulo pequeño
                    pygame.draw.rect(screen, banner['color'], (banner_2d[0]-8, banner_2d[1]-4, 16, 8))
                    pygame.draw.rect(screen, (0, 0, 0), (banner_2d[0]-8, banner_2d[1]-4, 16, 8), 1)
                except:
                    pass  # Ignorar errores de dibujo fuera de pantalla
                            
    def _render_spots(self, screen: pygame.Surface, camera_pos: Vector3D, camera_rotation: Vector3D,
                     screen_width: int, screen_height: int):
        """Renderiza los puntos especiales (penalti, centro)"""
        # Punto central
        center_2d = self.project_3d_to_2d(self.center_spot, camera_pos, camera_rotation, screen_width, screen_height)
        if center_2d and 0 <= center_2d[0] <= screen_width and 0 <= center_2d[1] <= screen_height:
            pygame.draw.circle(screen, self.line_color, center_2d, 3)
            
        # Puntos de penalti
        for spot in self.penalty_spots:
            spot_2d = self.project_3d_to_2d(spot, camera_pos, camera_rotation, screen_width, screen_height)
            if spot_2d and 0 <= spot_2d[0] <= screen_width and 0 <= spot_2d[1] <= screen_height:
                pygame.draw.circle(screen, self.line_color, spot_2d, 2)
                
    def get_field_bounds(self) -> Tuple[float, float, float, float]:
        """Retorna los límites de la cancha (min_x, max_x, min_y, max_y)"""
        half_length = self.field_length / 2
        half_width = self.field_width / 2
        
        # Añadir margen para las porterías
        return (
            -half_length - self.goal_depth - 5,  # min_x
            half_length + self.goal_depth + 5,   # max_x
            -half_width - 5,                     # min_y
            half_width + 5                       # max_y
        )
        
    def is_position_valid(self, pos: Vector3D) -> bool:
        """Verifica si una posición está dentro de los límites de la cancha"""
        min_x, max_x, min_y, max_y = self.get_field_bounds()
        return min_x <= pos.x <= max_x and min_y <= pos.y <= max_y and pos.z >= 0
    
    def _generate_stands(self):
        """Genera las gradas del estadio"""
        half_stadium_length = self.stadium_length / 2
        half_stadium_width = self.stadium_width / 2
        half_field_length = self.field_length / 2
        half_field_width = self.field_width / 2
        
        # Gradas laterales (lados largos)
        for side in [-1, 1]:  # Izquierda y derecha
            y_pos = side * (half_field_width + 10)  # 10m de separación del campo
            for tier in range(self.stand_tiers):
                tier_height = (tier + 1) * (self.stand_height / self.stand_tiers)
                tier_depth = tier * 3  # Cada nivel más atrás
                
                # Estructura de la grada
                stand_points = [
                    (-half_stadium_length, y_pos + side * tier_depth, tier_height),
                    (half_stadium_length, y_pos + side * tier_depth, tier_height),
                    (half_stadium_length, y_pos + side * (tier_depth + 3), tier_height + 3),
                    (-half_stadium_length, y_pos + side * (tier_depth + 3), tier_height + 3)
                ]
                self.stands.append(stand_points)
        
        # Gradas de fondo (lados cortos)
        for side in [-1, 1]:  # Atrás y adelante
            x_pos = side * (half_field_length + 10)
            for tier in range(self.stand_tiers):
                tier_height = (tier + 1) * (self.stand_height / self.stand_tiers)
                tier_depth = tier * 3
                
                stand_points = [
                    (x_pos + side * tier_depth, -half_stadium_width, tier_height),
                    (x_pos + side * tier_depth, half_stadium_width, tier_height),
                    (x_pos + side * (tier_depth + 3), half_stadium_width, tier_height + 3),
                    (x_pos + side * (tier_depth + 3), -half_stadium_width, tier_height + 3)
                ]
                self.stands.append(stand_points)
    
    def _generate_fans(self):
        """Genera aficionados en las gradas"""
        import random
        
        # Generar aficionados distribuidos en las gradas
        for stand in self.stands:
            # Calcular área de la grada
            for i in range(0, len(stand) - 1, 2):  # Cada par de puntos
                p1, p2 = stand[i], stand[i + 1]
                
                # Generar aficionados a lo largo de la grada
                num_fans = random.randint(15, 25)
                for j in range(num_fans):
                    t = j / num_fans
                    fan_x = p1[0] + t * (p2[0] - p1[0]) + random.uniform(-1, 1)
                    fan_y = p1[1] + t * (p2[1] - p1[1]) + random.uniform(-1, 1)
                    fan_z = p1[2] + random.uniform(0, 2)
                    
                    # Color aleatorio del equipo
                    fan_color = random.choice(self.fan_colors)
                    
                    self.fans.append({
                        'position': (fan_x, fan_y, fan_z),
                        'color': fan_color,
                        'animation_offset': random.uniform(0, 2 * math.pi)
                    })
    
    def _render_stands(self, screen: pygame.Surface, camera_pos: Vector3D, camera_rotation: Vector3D,
                      screen_width: int, screen_height: int):
        """Renderiza las gradas del estadio"""
        for stand in self.stands:
            # Convertir puntos 3D a 2D
            points_2d = []
            for point in stand:
                point_2d = self.project_3d_to_2d(point, camera_pos, camera_rotation, screen_width, screen_height)
                if point_2d:
                    points_2d.append(point_2d)
            
            # Dibujar la grada si tiene suficientes puntos
            if len(points_2d) >= 3:
                try:
                    pygame.draw.polygon(screen, self.stand_color, points_2d)
                    pygame.draw.polygon(screen, (80, 80, 100), points_2d, 2)  # Borde más oscuro
                except:
                    pass  # Ignorar errores de dibujo
    
    def _render_fans(self, screen: pygame.Surface, camera_pos: Vector3D, camera_rotation: Vector3D,
                    screen_width: int, screen_height: int):
        """Renderiza los aficionados en las gradas"""
        import time
        current_time = time.time()
        
        for fan in self.fans:
            # Animación simple de los aficionados
            animation_y = math.sin(current_time * 2 + fan['animation_offset']) * 0.5
            animated_pos = (
                fan['position'][0],
                fan['position'][1],
                fan['position'][2] + animation_y
            )
            
            fan_2d = self.project_3d_to_2d(animated_pos, camera_pos, camera_rotation, screen_width, screen_height)
            if fan_2d and 0 <= fan_2d[0] <= screen_width and 0 <= fan_2d[1] <= screen_height:
                try:
                    # Dibujar aficionado como un pequeño círculo
                    pygame.draw.circle(screen, fan['color'], fan_2d, 2)
                except:
                    pass
    
    def _render_players(self, screen: pygame.Surface, camera_pos: Vector3D, camera_rotation: Vector3D,
                       screen_width: int, screen_height: int):
        """Renderiza los jugadores en el campo"""
        import time
        current_time = time.time()
        
        for player in self.players:
            # Animación simple de movimiento
            animation_x = math.sin(current_time * 0.5 + player['animation_time']) * 2
            animation_y = math.cos(current_time * 0.3 + player['animation_time']) * 1
            
            animated_pos = (
                player['position'][0] + animation_x,
                player['position'][1] + animation_y,
                player['position'][2]
            )
            
            player_2d = self.project_3d_to_2d(animated_pos, camera_pos, camera_rotation, screen_width, screen_height)
            if player_2d and 0 <= player_2d[0] <= screen_width and 0 <= player_2d[1] <= screen_height:
                try:
                    # Dibujar jugador como un círculo más grande
                    pygame.draw.circle(screen, player['color'], player_2d, 4)
                    pygame.draw.circle(screen, (255, 255, 255), player_2d, 4, 1)  # Borde blanco
                    
                    # Dibujar número del jugador
                    font = pygame.font.Font(None, 16)
                    number_text = font.render(str(player['number']), True, (255, 255, 255))
                    text_rect = number_text.get_rect(center=(player_2d[0], player_2d[1] - 8))
                    screen.blit(number_text, text_rect)
                except:
                    pass
    
    def _generate_players(self):
        """Genera jugadores en el campo"""
        import random
        
        # Equipo 1 (rojo) - mitad izquierda
        team1_positions = [
            (-45, 0, 0),      # Portero
            (-35, -15, 0),    # Defensa izquierdo
            (-35, -5, 0),     # Defensa central izquierdo
            (-35, 5, 0),      # Defensa central derecho
            (-35, 15, 0),     # Defensa derecho
            (-20, -10, 0),    # Centrocampista izquierdo
            (-20, 10, 0),     # Centrocampista derecho
            (-10, -20, 0),    # Extremo izquierdo
            (-10, 0, 0),      # Centrocampista central
            (-10, 20, 0),     # Extremo derecho
            (-5, 0, 0),       # Delantero
        ]
        
        # Equipo 2 (azul) - mitad derecha
        team2_positions = [
            (45, 0, 0),       # Portero
            (35, -15, 0),     # Defensa izquierdo
            (35, -5, 0),      # Defensa central izquierdo
            (35, 5, 0),       # Defensa central derecho
            (35, 15, 0),      # Defensa derecho
            (20, -10, 0),     # Centrocampista izquierdo
            (20, 10, 0),      # Centrocampista derecho
            (10, -20, 0),     # Extremo izquierdo
            (10, 0, 0),       # Centrocampista central
            (10, 20, 0),      # Extremo derecho
            (5, 0, 0),        # Delantero
        ]
        
        # Agregar jugadores del equipo 1
        for i, pos in enumerate(team1_positions):
            self.players.append({
                'position': pos,
                'color': (255, 0, 0),  # Rojo
                'team': 1,
                'number': i + 1,
                'animation_time': random.uniform(0, 2 * math.pi)
            })
        
        # Agregar jugadores del equipo 2
        for i, pos in enumerate(team2_positions):
            self.players.append({
                'position': pos,
                'color': (0, 0, 255),  # Azul
                'team': 2,
                'number': i + 1,
                'animation_time': random.uniform(0, 2 * math.pi)
            })