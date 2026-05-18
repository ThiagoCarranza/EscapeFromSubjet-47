import arcade
import os
import random
from PIL import Image

# ==============================
# --- Configuración general ---
# ==============================
SCREEN_WIDTH = 1920
SCREEN_HEIGHT = 1080
SCREEN_TITLE = "Escape From Subjet #47"

# ==============================
# --- Escalas y velocidad ---
# ==============================
TILE_SCALING = 2
PLAYER_SCALING = 0.40
MOVEMENT_SPEED = 3

# ==============================
# --- Directorios y archivos ---
# ==============================
FILE_PATH = os.path.dirname(os.path.abspath(__file__))
MAPS_FILE = FILE_PATH + "/maps/"
CINEMATIC_FOLDER = os.path.join(FILE_PATH, "cinematicas")
MUSIC_FOLDER = os.path.join(FILE_PATH, "Sonido")
MUSIC_FILE = os.path.join(MUSIC_FOLDER, "Musica1.mp3")
CLOCK_FILE = os.path.join(MUSIC_FOLDER, "Reloj.mp3")

# --- Rutas de los sprites ---
PLAYER_PNG = os.path.join(FILE_PATH, "player_blue_16.png")
PORTAL_PNG = os.path.join(FILE_PATH, "portal_blue.png")
TRAP_PNG = os.path.join(FILE_PATH, "trap_red.png")

# ==============================
# --- Cinemáticas (viñetas) ---
# ==============================
TUTORIALS = [
    os.path.join(CINEMATIC_FOLDER, "Tutorial.png"),
    os.path.join(CINEMATIC_FOLDER, "Tutorial2.png"),
    os.path.join(CINEMATIC_FOLDER, "Tutorial3.png")
]

CINEMATICS = {
    f"{i:02}": os.path.join(CINEMATIC_FOLDER, f"cinematica{i:02}.png")
    for i in range(1, 23)
}

CINEMATICS_BY_MOMENT = {
    1: [CINEMATICS[f"{i:02}"] for i in range(1, 7)],
    2: [CINEMATICS[f"{i:02}"] for i in range(7, 12)],
    3: [CINEMATICS[f"{i:02}"] for i in range(12, 17)],
    4: [CINEMATICS[f"{i:02}"] for i in range(17, 23)]
}

# ==============================
# --- Clase: Menú principal ---
# ==============================
class MenuView(arcade.View):
    """Vista del menú principal"""
    def __init__(self):
        super().__init__()
        image_path = os.path.join(CINEMATIC_FOLDER, "menu.png")
        self.sprite_list = arcade.SpriteList()
        sprite = arcade.Sprite(image_path)
        sprite.center_x = SCREEN_WIDTH // 2
        sprite.center_y = SCREEN_HEIGHT // 2
        sprite.width = SCREEN_WIDTH
        sprite.height = SCREEN_HEIGHT
        self.sprite_list.append(sprite)

    def on_draw(self):
        self.clear()
        self.sprite_list.draw()

    def on_key_press(self, key, modifiers):
        """Cuando presionamos ENTER, comenzamos la historia/tutorial"""
        if key == arcade.key.ENTER:
            story_images = TUTORIALS + CINEMATICS_BY_MOMENT[1]
            story = StoryView(story_images, next_level=1)
            self.window.show_view(story)
        elif key == arcade.key.F11:
            self.window.set_fullscreen(not self.window.fullscreen)
            self.window.set_viewport(0, self.window.width, 0, self.window.height)

# ==============================
# --- Clase: Historia/Cinemática ---
# ==============================
class StoryView(arcade.View):
    """Muestra una secuencia de imágenes (historia o cinemática)"""
    def __init__(self, images, next_level):
        super().__init__()
        self.next_level = next_level
        self.current_index = 0

        # Sprites
        self.sprites = []
        self.sprite_list = arcade.SpriteList()
        for img_path in images:
            sprite = arcade.Sprite(img_path)
            sprite.center_x = SCREEN_WIDTH // 2
            sprite.center_y = SCREEN_HEIGHT // 2
            sprite.width = SCREEN_WIDTH
            sprite.height = SCREEN_HEIGHT
            self.sprites.append(sprite)
            self.sprite_list.append(sprite)

        # Sonidos
        self.sounds = []
        for img_path in images:
            base_name = os.path.basename(img_path)
            num = ''.join([c for c in base_name if c.isdigit()])
            sound_path = os.path.join(MUSIC_FOLDER, f"sonido{num}.mp3")
            if os.path.exists(sound_path):
                self.sounds.append(arcade.load_sound(sound_path))
            else:
                self.sounds.append(None)
        self.current_player = None

    def play_current_sound(self):
        """Reproduce el sonido de la cinemática actual"""
        if self.current_player:
            arcade.stop_sound(self.current_player)
        sound = self.sounds[self.current_index]
        if sound:
            self.current_player = arcade.play_sound(sound, volume=0.6)

    def on_show(self):
        self.play_current_sound()

    def on_draw(self):
        self.clear()
        temp_list = arcade.SpriteList()
        temp_list.append(self.sprites[self.current_index])
        temp_list.draw()
        arcade.draw_text(
            "← → para navegar, ENTER para continuar",
            SCREEN_WIDTH / 2,
            30,
            arcade.color.WHITE,
            16,
            anchor_x="center"
        )

    def on_key_press(self, key, modifiers):
        if key == arcade.key.RIGHT and self.current_index < len(self.sprites) - 1:
            self.current_index += 1
            self.play_current_sound()
        elif key == arcade.key.LEFT and self.current_index > 0:
            self.current_index -= 1
            self.play_current_sound()
        elif key == arcade.key.ENTER:
            if self.current_player:
                arcade.stop_sound(self.current_player)
            self.current_player = None
            game = Game(self.next_level)
            game.setup()
            self.window.show_view(game)
        elif key == arcade.key.F11:
            self.window.set_fullscreen(not self.window.fullscreen)
            self.window.set_viewport(0, self.window.width, 0, self.window.height)

# ==============================
# --- Clase: Game Over ---
# ==============================
class GameOverView(arcade.View):
    def __init__(self, music_player=None):
        super().__init__()
        image_path = os.path.join(CINEMATIC_FOLDER, "perdiste.png")
        self.sprite_list = arcade.SpriteList()
        sprite = arcade.Sprite(image_path)
        sprite.center_x = SCREEN_WIDTH // 2
        sprite.center_y = SCREEN_HEIGHT // 2
        sprite.width = SCREEN_WIDTH
        sprite.height = SCREEN_HEIGHT
        self.sprite_list.append(sprite)
        self.music_player = music_player

    def on_draw(self):
        self.clear()
        self.sprite_list.draw()

    def on_key_press(self, key, modifiers):
        if key == arcade.key.ENTER:
            if self.music_player:
                arcade.stop_sound(self.music_player)
            menu = MenuView()
            self.window.show_view(menu)
        elif key == arcade.key.F11:
            self.window.set_fullscreen(not self.window.fullscreen)
            self.window.set_viewport(0, self.window.width, 0, self.window.height)

# ==============================
# --- Clase: Trampa matemática ---
# ==============================
class MathTrapView(arcade.View):
    def __init__(self, game_view, trap_sprite):
        super().__init__()
        self.game_view = game_view
        self.trap_sprite = trap_sprite
        self.problem, self.options, self.correct_answer = self.load_random_exercise()
        self.user_input = ""
        self.error_message = ""

        trap_image_path = os.path.join(CINEMATIC_FOLDER, "Trampa.png")
        self.sprite_list = arcade.SpriteList()
        sprite = arcade.Sprite(trap_image_path)
        sprite.center_x = SCREEN_WIDTH // 2
        sprite.center_y = SCREEN_HEIGHT // 2
        sprite.width = SCREEN_WIDTH
        sprite.height = SCREEN_HEIGHT
        self.sprite_list.append(sprite)

    def load_random_exercise(self):
        ejercicios_path = os.path.join(FILE_PATH, "ejercicios")
        files = [f for f in os.listdir(ejercicios_path) if f.endswith(".txt")]
        if not files:
            return "No hay ejercicios cargados", ["a) Error", "b) Error", "c) Error", "d) Error"], "1"
        choice = random.choice(files)
        with open(os.path.join(ejercicios_path, choice), "r", encoding="utf-8") as f:
            lines = f.read().strip().split("\n")
        if len(lines) >= 8:
            problem = "\n".join(lines[0:3])
            options = lines[3:7]
            correct_answer = lines[7].strip()
            return problem, options, correct_answer
        return "Ejercicio inválido", ["a) Error", "b) Error", "c) Error", "d) Error"], "1"

    def on_draw(self):
        self.clear()
        self.sprite_list.draw()
        arcade.draw_text("¡Has caído en una trampa!", SCREEN_WIDTH/2, SCREEN_HEIGHT-80, arcade.color.RED, 30, anchor_x="center")
        arcade.draw_text(self.problem, SCREEN_WIDTH/2, SCREEN_HEIGHT-140, arcade.color.WHITE, 18, anchor_x="center", width=800, align="center")
        y_pos = SCREEN_HEIGHT - 220
        for i, option in enumerate(self.options):
            arcade.draw_text(option, SCREEN_WIDTH/2, y_pos - i*40, arcade.color.YELLOW, 16, anchor_x="center")
        arcade.draw_text("Presiona 1-4 para responder | ENTER para confirmar", SCREEN_WIDTH/2, 100, arcade.color.GRAY, 16, anchor_x="center")
        if self.user_input:
            arcade.draw_text(f"Tu respuesta: {self.user_input}", SCREEN_WIDTH/2, 60, arcade.color.CYAN, 20, anchor_x="center")
        if self.error_message:
            arcade.draw_text(self.error_message, SCREEN_WIDTH/2, 30, arcade.color.ORANGE_RED, 16, anchor_x="center")

    def on_key_press(self, key, modifiers):
        if key in (arcade.key.KEY_1, arcade.key.KEY_2, arcade.key.KEY_3, arcade.key.KEY_4):
            self.user_input = chr(key - arcade.key.KEY_1 + ord('a'))
            self.error_message = ""
        elif key == arcade.key.ENTER and self.user_input:
            user_answer = str(ord(self.user_input) - ord('a') + 1)
            if user_answer == self.correct_answer:
                if self.trap_sprite and self.trap_sprite in self.game_view.trap_list:
                    self.trap_sprite.kill()
                self.game_view.in_trap = False
                self.window.show_view(self.game_view)
            else:
                self.game_view.time_left -= 15
                self.error_message = "Respuesta incorrecta, -15 segundos."
                self.user_input = ""
                if self.game_view.time_left <= 0:
                    if self.game_view.clock_player:
                        arcade.stop_sound(self.game_view.clock_player)
                    if self.game_view.music_player:
                        self.window.show_view(GameOverView(music_player=self.game_view.music_player))
                    else:
                        self.window.show_view(GameOverView())
        elif key == arcade.key.F11:
            self.window.set_fullscreen(not self.window.fullscreen)
            self.window.set_viewport(0, self.window.width, 0, self.window.height)

# ==============================
# --- Clase: Juego principal ---
# ==============================
class Game(arcade.View):
    def __init__(self, level=1):
        super().__init__()
        self.level = level
        self.player_list = arcade.SpriteList()
        self.wall_list = None
        self.ground_list = None
        self.portal_list = arcade.SpriteList()
        self.trap_list = arcade.SpriteList()
        self.player_sprite = None

        # Animaciones
        self.player_textures = {
            "down": [arcade.load_texture(f"personaje/abajo{i}.png") for i in range(3)],
            "up": [arcade.load_texture(f"personaje/arriba{i}.png") for i in range(3)],
            "right": [arcade.load_texture(f"personaje/derecha{i}.png") for i in range(3)],
            "left": [arcade.load_texture(f"personaje/izquierda{i}.png") for i in range(3)],
        }
        self.player_direction = "down"
        self.player_texture_index = 0
        self.player_animation_timer = 0

        # TileMap y cámara
        self.tile_map = None
        self.scene = None
        self.camera = arcade.Camera2D(zoom=3)

        # Tiempo y sonidos
        self.time_left = 90
        self.clock_sound = arcade.load_sound(CLOCK_FILE)
        self.clock_player = None
        self.music_player = None
        self.background_music = arcade.load_sound(MUSIC_FILE)
        self.trap_message_time = 0
        self.in_trap = False

    def setup(self):
        self.time_left = 90
        if not self.clock_player:
            self.clock_player = arcade.play_sound(self.clock_sound, volume=0.5)
        if not self.music_player:
            self.music_player = arcade.play_sound(self.background_music, volume=0.5)

        # Crear sprites por defecto
        for path, color in [
            (PLAYER_PNG, (0, 0, 255, 255)),
            (PORTAL_PNG, (0, 200, 255, 255)),
            (TRAP_PNG, (255, 0, 0, 255))
        ]:
            if not os.path.exists(path):
                img = Image.new("RGBA", (16, 16), color)
                img.save(path)

        # Cargar mapa
        layer_options = {"paredes": {"use_spatial_hash": True}, "suelo": {"use_spatial_hash": False}}
        lvl_path = MAPS_FILE + f"lvl{self.level}/LVL{self.level}.tmx"
        if not os.path.exists(lvl_path):
            print("No hay más niveles :)")
            arcade.close_window()
            return

        self.tile_map = arcade.load_tilemap(lvl_path, TILE_SCALING, layer_options)
        self.scene = arcade.Scene.from_tilemap(self.tile_map)
        self.wall_list = self.scene["paredes"]
        self.ground_list = self.scene["suelo"]

        # Jugador
        self.player_sprite = arcade.Sprite(PLAYER_PNG, PLAYER_SCALING)
        if "player" in self.tile_map.object_lists:
            for obj in self.tile_map.object_lists["player"]:
                self.player_sprite.center_x = obj.shape[0]
                self.player_sprite.center_y = obj.shape[1]
                break
        else:
            self.player_sprite.center_x = 64
            self.player_sprite.center_y = 64
        self.player_list.append(self.player_sprite)

        # Portal
        if "portal" in self.tile_map.object_lists:
            for obj in self.tile_map.object_lists["portal"]:
                portal = arcade.Sprite(PORTAL_PNG, 0.5)
                portal.center_x = obj.shape[0]
                portal.center_y = obj.shape[1]
                self.portal_list.append(portal)

        # Trampas
        if "trampa" in self.tile_map.object_lists:
            for obj in self.tile_map.object_lists["trampa"]:
                trap = arcade.Sprite(TRAP_PNG, 2)
                trap.center_x = obj.shape[0]
                trap.center_y = obj.shape[1]
                self.trap_list.append(trap)

    def on_draw(self):
        self.clear()
        with self.camera.activate():
            if self.scene:
                self.scene.draw(pixelated=True)
            self.player_list.draw(pixelated=True)
            self.portal_list.draw(pixelated=True)
            self.trap_list.draw(pixelated=True)
        arcade.draw_text(f"Tiempo: {int(self.time_left)}", 20, SCREEN_HEIGHT - 40, arcade.color.WHITE, 20)

    def collides(self, sprite, sprite_list):
        return sprite.collides_with_list(sprite_list)

    def player_moves(self, key):
        if key == arcade.key.W:
            self.player_sprite.change_y = MOVEMENT_SPEED
            self.player_direction = "up"
        elif key == arcade.key.S:
            self.player_sprite.change_y = -MOVEMENT_SPEED
            self.player_direction = "down"
        elif key == arcade.key.A:
            self.player_sprite.change_x = -MOVEMENT_SPEED
            self.player_direction = "left"
        elif key == arcade.key.D:
            self.player_sprite.change_x = MOVEMENT_SPEED
            self.player_direction = "right"

    def on_update(self, delta_time):
        self.time_left -= delta_time
        if self.time_left <= 0:
            if self.clock_player:
                arcade.stop_sound(self.clock_player)
            if self.music_player:
                self.window.show_view(GameOverView(music_player=self.music_player))
            else:
                self.window.show_view(GameOverView())
            return

        if self.collides(self.player_sprite, self.trap_list) and not self.in_trap:
            self.in_trap = True
            trap_sprite = self.collides(self.player_sprite, self.trap_list)[0]
            trap_view = MathTrapView(self, trap_sprite)
            self.window.show_view(trap_view)

        last_pos = self.player_sprite.position
        self.player_sprite.update()

        if self.collides(self.player_sprite, self.wall_list):
            self.player_sprite.position = last_pos
            self.player_sprite.change_x = 0
            self.player_sprite.change_y = 0

        if self.collides(self.player_sprite, self.portal_list):
            if self.clock_player:
                arcade.stop_sound(self.clock_player)
            if self.music_player:
                arcade.stop_sound(self.music_player)
            next_level = self.level + 1
            if next_level <= 4:
                story_images = CINEMATICS_BY_MOMENT.get(next_level, [])
                story = StoryView(story_images, next_level=next_level)
                self.window.show_view(story)
            else:
                self.window.show_view(MenuView())

        if self.player_sprite.change_x != 0 or self.player_sprite.change_y != 0:
            self.player_animation_timer += delta_time
            if self.player_animation_timer > 0.15:
                self.player_animation_timer = 0
                self.player_texture_index = (self.player_texture_index + 1) % 3
                self.player_sprite.texture = self.player_textures[self.player_direction][self.player_texture_index]

        self.camera.position = (self.player_sprite.center_x, self.player_sprite.center_y)

    def on_key_press(self, key, modifiers):
        self.player_moves(key)
        if key == arcade.key.F11:
            self.window.set_fullscreen(not self.window.fullscreen)
            self.window.set_viewport(0, self.window.width, 0, self.window.height)

    def on_key_release(self, key, modifiers):
        if key in (arcade.key.W, arcade.key.S):
            self.player_sprite.change_y = 0
        elif key in (arcade.key.A, arcade.key.D):
            self.player_sprite.change_x = 0

# ==============================
# --- Función principal ---
# ==============================
def main():
    window = arcade.Window(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE, fullscreen=False)
    window.show_view(MenuView())
    arcade.run()

if __name__ == "__main__":
    main()
