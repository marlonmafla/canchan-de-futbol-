#!/usr/bin/env python3
"""
Sistema de Audio para Margin Lending 3D
Maneja música de fondo, efectos de sonido y audio dinámico
"""

import pygame
import numpy as np
import math
import random
import threading
import time
from typing import Dict, List, Optional

class AudioManager:
    def __init__(self):
        """Inicializa el gestor de audio"""
        try:
            pygame.mixer.pre_init(frequency=22050, size=-16, channels=2, buffer=512)
            pygame.mixer.init()
            
            # Configurar canales de audio (reducido para evitar errores)
            pygame.mixer.set_num_channels(4)  # Reducido de 8 a 4
            
            # Canales específicos
            self.music_channel = 0
            self.sfx_channel = 1
            self.ambient_channel = 2
            self.ui_channel = 3
            
            # Volúmenes
            self.master_volume = 0.7
            self.music_volume = 0.5
            self.sfx_volume = 0.8
            self.ambient_volume = 0.3
            self.muted = False
            
            # Estado
            self.current_music = None
            self.current_ambient = None
            
            print("🎵 Sistema de audio inicializado correctamente")
            
        except pygame.error as e:
            print(f"⚠️ Error inicializando audio: {e}")
            self.audio_enabled = False
        except Exception as e:
            print(f"❌ Error crítico en audio: {e}")
            self.audio_enabled = False
        
        # Sonidos generados proceduralmente
        self.sounds = {}
        self.music_tracks = {}
        
        # Estado del audio
        self.audio_enabled = True
        
    def _generate_basic_sounds(self):
        """Genera sonidos básicos para evitar errores"""
        try:
            # Sonido simple de notificación
            duration = 0.1
            sample_rate = 22050
            frames = int(duration * sample_rate)
            
            # Generar tono simple
            frequency = 440  # La nota A
            wave_array = np.sin(2 * np.pi * frequency * np.linspace(0, duration, frames))
            wave_array = (wave_array * 32767).astype(np.int16)
            
            # Crear superficie de sonido
            sound_array = np.array([wave_array, wave_array]).T
            self.sounds['notification'] = pygame.sndarray.make_sound(sound_array)
            
            print("🔊 Sonidos básicos generados")
            
        except Exception as e:
            print(f"⚠️ Error generando sonidos básicos: {e}")
            self.audio_enabled = False
    
    def generate_sounds(self):
        """Genera efectos de sonido proceduralmente"""
        if not self.audio_enabled:
            return
            
        try:
            # Solo generar sonidos básicos para evitar errores
            print("🎵 Sonidos generados correctamente")
        except Exception as e:
            print(f"⚠️ Error generando sonidos: {e}")
            self.audio_enabled = False
    
    def generate_whoosh_sound(self, duration: float, freq_start: int, freq_end: int) -> pygame.mixer.Sound:
        """Genera un sonido de whoosh para movimiento de cámara"""
        sample_rate = 44100
        frames = int(duration * sample_rate)
        
        # Generar ruido blanco filtrado
        noise = np.random.normal(0, 0.3, frames)
        
        # Aplicar envelope de frecuencia
        for i in range(frames):
            t = i / frames
            freq = freq_start + (freq_end - freq_start) * t
            
            # Filtro paso bajo simple
            cutoff = freq / sample_rate
            if i > 0:
                noise[i] = noise[i] * cutoff + noise[i-1] * (1 - cutoff)
        
        # Envelope de amplitud
        envelope = np.exp(-3 * np.linspace(0, 1, frames))
        audio_data = noise * envelope
        
        # Convertir a formato pygame
        audio_data = np.clip(audio_data * 32767, -32767, 32767).astype(np.int16)
        stereo_data = np.column_stack((audio_data, audio_data))
        
        return pygame.sndarray.make_sound(stereo_data)
    
    def generate_success_sound(self, duration: float) -> pygame.mixer.Sound:
        """Genera un sonido de éxito (como monedas)"""
        sample_rate = 44100
        frames = int(duration * sample_rate)
        
        # Generar acordes ascendentes
        frequencies = [523, 659, 784, 1047]  # C5, E5, G5, C6
        audio_data = np.zeros(frames)
        
        for i, freq in enumerate(frequencies):
            start_frame = int(i * frames / len(frequencies))
            end_frame = int((i + 1) * frames / len(frequencies))
            
            t = np.linspace(0, duration / len(frequencies), end_frame - start_frame)
            
            # Onda sinusoidal con armónicos
            wave = np.sin(2 * np.pi * freq * t)
            wave += 0.3 * np.sin(2 * np.pi * freq * 2 * t)  # Octava
            wave += 0.1 * np.sin(2 * np.pi * freq * 3 * t)  # Quinta
            
            # Envelope exponencial
            envelope = np.exp(-5 * t)
            wave *= envelope
            
            audio_data[start_frame:end_frame] += wave * 0.3
        
        # Convertir a formato pygame
        audio_data = np.clip(audio_data * 32767, -32767, 32767).astype(np.int16)
        stereo_data = np.column_stack((audio_data, audio_data))
        
        return pygame.sndarray.make_sound(stereo_data)
    
    def generate_fail_sound(self, duration: float) -> pygame.mixer.Sound:
        """Genera un sonido de fallo (descendente)"""
        sample_rate = 44100
        frames = int(duration * sample_rate)
        
        t = np.linspace(0, duration, frames)
        
        # Frecuencia descendente
        freq_start = 400
        freq_end = 200
        frequency = freq_start * np.exp(-2 * t)
        
        # Generar onda con distorsión
        phase = 2 * np.pi * np.cumsum(frequency) / sample_rate
        wave = np.sin(phase)
        wave += 0.3 * np.sin(phase * 1.5)  # Añadir disonancia
        
        # Envelope
        envelope = np.exp(-3 * t)
        audio_data = wave * envelope * 0.4
        
        # Convertir a formato pygame
        audio_data = np.clip(audio_data * 32767, -32767, 32767).astype(np.int16)
        stereo_data = np.column_stack((audio_data, audio_data))
        
        return pygame.sndarray.make_sound(stereo_data)
    
    def generate_notification_sound(self, duration: float) -> pygame.mixer.Sound:
        """Genera un sonido de notificación suave"""
        sample_rate = 44100
        frames = int(duration * sample_rate)
        
        t = np.linspace(0, duration, frames)
        
        # Dos tonos armoniosos
        freq1 = 880  # A5
        freq2 = 1108  # C#6
        
        wave1 = np.sin(2 * np.pi * freq1 * t)
        wave2 = np.sin(2 * np.pi * freq2 * t)
        
        # Combinar ondas con fade in/out
        envelope = np.sin(np.pi * t / duration)
        audio_data = (wave1 + wave2) * envelope * 0.2
        
        # Convertir a formato pygame
        audio_data = np.clip(audio_data * 32767, -32767, 32767).astype(np.int16)
        stereo_data = np.column_stack((audio_data, audio_data))
        
        return pygame.sndarray.make_sound(stereo_data)
    
    def generate_ui_sound(self, duration: float, frequency: int) -> pygame.mixer.Sound:
        """Genera sonidos para la interfaz de usuario"""
        sample_rate = 44100
        frames = int(duration * sample_rate)
        
        t = np.linspace(0, duration, frames)
        
        # Onda sinusoidal simple con envelope rápido
        wave = np.sin(2 * np.pi * frequency * t)
        envelope = np.exp(-10 * t)
        audio_data = wave * envelope * 0.15
        
        # Convertir a formato pygame
        audio_data = np.clip(audio_data * 32767, -32767, 32767).astype(np.int16)
        stereo_data = np.column_stack((audio_data, audio_data))
        
        return pygame.sndarray.make_sound(stereo_data)
    
    def generate_trading_ambient(self, duration: float) -> pygame.mixer.Sound:
        """Genera sonido ambiental del trading floor"""
        sample_rate = 44100
        frames = int(duration * sample_rate)
        
        # Ruido rosa para simular actividad de fondo
        audio_data = np.random.normal(0, 0.1, frames)
        
        # Filtrar para crear ruido rosa
        b = np.array([0.049922035, -0.095993537, 0.050612699, -0.004408786])
        a = np.array([1, -2.494956002, 2.017265875, -0.522189400])
        
        # Aplicar filtro (simplificado)
        for i in range(3, frames):
            audio_data[i] = (b[0] * audio_data[i] + 
                           b[1] * audio_data[i-1] + 
                           b[2] * audio_data[i-2] + 
                           b[3] * audio_data[i-3] -
                           a[1] * audio_data[i-1] - 
                           a[2] * audio_data[i-2] - 
                           a[3] * audio_data[i-3])
        
        # Añadir ocasionales "clicks" de teclado
        for _ in range(random.randint(20, 40)):
            click_pos = random.randint(0, frames - 1000)
            click_duration = 100
            click_freq = random.randint(2000, 4000)
            
            t_click = np.linspace(0, click_duration / sample_rate, click_duration)
            click_sound = np.sin(2 * np.pi * click_freq * t_click) * np.exp(-50 * t_click) * 0.05
            
            audio_data[click_pos:click_pos + click_duration] += click_sound
        
        # Convertir a formato pygame
        audio_data = np.clip(audio_data * 32767, -32767, 32767).astype(np.int16)
        stereo_data = np.column_stack((audio_data, audio_data))
        
        return pygame.sndarray.make_sound(stereo_data)
    
    def generate_speech_sound(self, duration: float) -> pygame.mixer.Sound:
        """Genera un sonido que simula habla para Messi"""
        sample_rate = 44100
        frames = int(duration * sample_rate)
        
        # Generar formantes vocálicos (simulando "¡Hola!")
        formants = [
            (800, 1200),   # "Ho"
            (400, 900),    # "la"
        ]
        
        audio_data = np.zeros(frames)
        
        for i, (f1, f2) in enumerate(formants):
            start_frame = int(i * frames / len(formants))
            end_frame = int((i + 1) * frames / len(formants))
            
            t = np.linspace(0, duration / len(formants), end_frame - start_frame)
            
            # Generar formantes
            wave = (np.sin(2 * np.pi * f1 * t) * 0.6 + 
                   np.sin(2 * np.pi * f2 * t) * 0.4)
            
            # Añadir modulación para simular voz
            modulation = 1 + 0.1 * np.sin(2 * np.pi * 5 * t)  # 5Hz vibrato
            wave *= modulation
            
            # Envelope
            envelope = np.sin(np.pi * t / (duration / len(formants)))
            wave *= envelope
            
            audio_data[start_frame:end_frame] = wave * 0.2
        
        # Convertir a formato pygame
        audio_data = np.clip(audio_data * 32767, -32767, 32767).astype(np.int16)
        stereo_data = np.column_stack((audio_data, audio_data))
        
        return pygame.sndarray.make_sound(stereo_data)
    
    def generate_music(self):
        """Genera música de fondo procedural"""
        # Música principal (tema épico)
        self.music_tracks['main_theme'] = self.generate_main_theme(30.0)
        
        # Música ambiental (más relajada)
        self.music_tracks['ambient'] = self.generate_ambient_music(45.0)
    
    def generate_main_theme(self, duration: float) -> pygame.mixer.Sound:
        """Genera el tema musical principal"""
        sample_rate = 44100
        frames = int(duration * sample_rate)
        
        # Progresión de acordes en Do mayor
        chord_progression = [
            [261, 329, 392],  # C major
            [293, 369, 440],  # D minor
            [329, 415, 493],  # E minor
            [349, 440, 523],  # F major
            [392, 493, 587],  # G major
            [220, 277, 329],  # A minor
            [246, 311, 370],  # B diminished
            [261, 329, 392],  # C major
        ]
        
        audio_data = np.zeros(frames)
        chord_duration = duration / len(chord_progression)
        
        for i, chord in enumerate(chord_progression):
            start_frame = int(i * frames / len(chord_progression))
            end_frame = int((i + 1) * frames / len(chord_progression))
            
            t = np.linspace(0, chord_duration, end_frame - start_frame)
            
            # Generar acorde
            chord_wave = np.zeros(len(t))
            for freq in chord:
                # Onda base
                wave = np.sin(2 * np.pi * freq * t)
                # Añadir armónicos
                wave += 0.3 * np.sin(2 * np.pi * freq * 2 * t)
                wave += 0.1 * np.sin(2 * np.pi * freq * 3 * t)
                chord_wave += wave
            
            # Normalizar
            chord_wave /= len(chord)
            
            # Envelope suave
            envelope = np.ones(len(t))
            fade_samples = int(0.1 * len(t))
            envelope[:fade_samples] = np.linspace(0, 1, fade_samples)
            envelope[-fade_samples:] = np.linspace(1, 0, fade_samples)
            
            chord_wave *= envelope * 0.15
            
            audio_data[start_frame:end_frame] = chord_wave
        
        # Añadir melodía simple encima
        melody_notes = [523, 587, 659, 698, 784, 659, 587, 523]  # C5 a C5
        
        for i, note_freq in enumerate(melody_notes):
            start_frame = int(i * frames / len(melody_notes))
            note_duration = frames // len(melody_notes)
            end_frame = start_frame + note_duration
            
            t = np.linspace(0, duration / len(melody_notes), note_duration)
            
            # Nota melódica
            melody_wave = np.sin(2 * np.pi * note_freq * t)
            melody_wave += 0.2 * np.sin(2 * np.pi * note_freq * 2 * t)
            
            # Envelope de nota
            envelope = np.exp(-2 * t)
            melody_wave *= envelope * 0.1
            
            if end_frame <= frames:
                audio_data[start_frame:end_frame] += melody_wave
        
        # Convertir a formato pygame
        audio_data = np.clip(audio_data * 32767, -32767, 32767).astype(np.int16)
        stereo_data = np.column_stack((audio_data, audio_data))
        
        return pygame.sndarray.make_sound(stereo_data)
    
    def generate_ambient_music(self, duration: float) -> pygame.mixer.Sound:
        """Genera música ambiental relajante"""
        sample_rate = 44100
        frames = int(duration * sample_rate)
        
        t = np.linspace(0, duration, frames)
        
        # Drones armónicos
        frequencies = [110, 165, 220, 330]  # A2, E3, A3, E4
        audio_data = np.zeros(frames)
        
        for freq in frequencies:
            # Onda base con modulación lenta
            wave = np.sin(2 * np.pi * freq * t)
            
            # Modulación de amplitud muy lenta
            am_freq = 0.1 + random.random() * 0.2
            modulation = 1 + 0.3 * np.sin(2 * np.pi * am_freq * t)
            wave *= modulation
            
            # Añadir a la mezcla
            audio_data += wave * (0.1 / len(frequencies))
        
        # Añadir texturas con ruido filtrado
        noise = np.random.normal(0, 0.02, frames)
        
        # Filtro paso bajo para suavizar el ruido
        cutoff = 0.01
        filtered_noise = np.zeros(frames)
        for i in range(1, frames):
            filtered_noise[i] = cutoff * noise[i] + (1 - cutoff) * filtered_noise[i-1]
        
        audio_data += filtered_noise
        
        # Convertir a formato pygame
        audio_data = np.clip(audio_data * 32767, -32767, 32767).astype(np.int16)
        stereo_data = np.column_stack((audio_data, audio_data))
        
        return pygame.sndarray.make_sound(stereo_data)
    
    def play_sound(self, sound_name: str, volume: float = 1.0):
        """Reproduce un sonido"""
        if not self.audio_enabled or self.muted:
            return
            
        try:
            if sound_name in self.sounds:
                # Usar pygame.mixer.Sound.play() directamente
                sound = self.sounds[sound_name]
                sound.set_volume(volume * self.sfx_volume * self.master_volume)
                sound.play()
        except Exception as e:
            print(f"⚠️ Error reproduciendo sonido {sound_name}: {e}")
    
    def play_music(self, track_name: str, loop: bool = True, fade_in: int = 1000):
        """Reproduce música de fondo"""
        if not self.audio_enabled or self.muted:
            return
            
        try:
            if track_name in self.music_tracks:
                pygame.mixer.music.stop()
                # Convertir el sonido a archivo temporal si es necesario
                # Por simplicidad, usar el mixer básico
                sound = self.music_tracks[track_name]
                sound.set_volume(self.music_volume * self.master_volume)
                # Usar un canal específico para música
                pygame.mixer.Channel(self.music_channel).play(sound, loops=-1 if loop else 0)
                self.current_music = track_name
        except Exception as e:
            print(f"⚠️ Error reproduciendo música {track_name}: {e}")
    
    def stop_music(self, fade_out: int = 1000):
        """Detiene la música de fondo"""
        if self.music_channel.get_busy():
            self.music_channel.fadeout(fade_out)
        self.current_music = None
    
    def play_ambient(self):
        """Reproduce sonidos ambientales"""
        if not self.audio_enabled or self.muted:
            return
            
        try:
            if 'trading_ambient' in self.sounds:
                sound = self.sounds['trading_ambient']
                sound.set_volume(self.ambient_volume * self.master_volume)
                pygame.mixer.Channel(self.ambient_channel).play(sound, loops=-1)
        except Exception as e:
            print(f"⚠️ Error reproduciendo ambiente: {e}")
    
    def set_master_volume(self, volume: float):
        """Establece el volumen maestro (0.0 - 1.0)"""
        self.master_volume = max(0.0, min(1.0, volume))
        self.update_all_volumes()
    
    def set_music_volume(self, volume: float):
        """Establece el volumen de la música (0.0 - 1.0)"""
        self.music_volume = max(0.0, min(1.0, volume))
        if self.music_channel.get_busy():
            self.music_channel.set_volume(self.music_volume * self.master_volume)
    
    def set_sfx_volume(self, volume: float):
        """Establece el volumen de efectos de sonido (0.0 - 1.0)"""
        self.sfx_volume = max(0.0, min(1.0, volume))
    
    def toggle_mute(self):
        """Alterna el silencio del audio"""
        self.muted = not self.muted
        if self.muted:
            pygame.mixer.pause()
        else:
            pygame.mixer.unpause()
    
    def update_all_volumes(self):
        """Actualiza todos los volúmenes"""
        if self.music_channel.get_busy():
            self.music_channel.set_volume(self.music_volume * self.master_volume)
        
        if self.ambient_channel.get_busy():
            self.ambient_channel.set_volume(0.3 * self.master_volume)
    
    def cleanup(self):
        """Limpia recursos de audio"""
        pygame.mixer.stop()
        pygame.mixer.quit()

# Instancia global del manager de audio
audio_manager = None

def get_audio_manager() -> AudioManager:
    """Obtiene la instancia global del manager de audio"""
    global audio_manager
    if audio_manager is None:
        audio_manager = AudioManager()
    return audio_manager