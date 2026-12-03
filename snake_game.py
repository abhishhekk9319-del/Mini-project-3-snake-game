import os
import random
import pygame


class SnakeGame:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Snake Game")

        self.width = 720
        self.height = 720
        self.cell_size = 20
        self.grid_size = self.width // self.cell_size

        self.screen = pygame.display.set_mode((self.width, self.height))
        self.clock = pygame.time.Clock()

        self.font = pygame.font.SysFont("arial", 24, bold=True)
        self.title_font = pygame.font.SysFont("arial", 44, bold=True)
        self.small_font = pygame.font.SysFont("arial", 18)

        self.load_high_score()
        self.reset_game()
        self.state = "start"
        self.running = True

    def load_high_score(self):
        path = os.path.join(os.path.dirname(__file__), "snake_highscore.txt")
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as handle:
                try:
                    self.high_score = int(handle.read().strip())
                except ValueError:
                    self.high_score = 0
        else:
            self.high_score = 0

    def save_high_score(self):
        path = os.path.join(os.path.dirname(__file__), "snake_highscore.txt")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(str(self.high_score))

    def reset_game(self):
        self.snake = [(self.grid_size // 2, self.grid_size // 2)]
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.score = 0
        self.food = self.spawn_food()
        self.game_over = False
        self.paused = False
        self.speed = 8

    def spawn_food(self):
        while True:
            position = (
                random.randint(0, self.grid_size - 1),
                random.randint(0, self.grid_size - 1),
            )
            if position not in self.snake:
                return position

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif self.state == "start":
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.state = "playing"
                elif self.game_over:
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_r):
                        self.reset_game()
                        self.state = "playing"
                elif event.key == pygame.K_SPACE:
                    self.paused = not self.paused
                elif event.key == pygame.K_r:
                    self.reset_game()
                    self.state = "playing"
                elif event.key in (pygame.K_UP, pygame.K_w):
                    if self.direction != (0, 1):
                        self.next_direction = (-1, 0)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    if self.direction != (0, -1):
                        self.next_direction = (1, 0)
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    if self.direction != (1, 0):
                        self.next_direction = (0, -1)
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    if self.direction != (-1, 0):
                        self.next_direction = (0, 1)

    def update(self):
        if self.state != "playing" or self.paused or self.game_over:
            return

        self.direction = self.next_direction
        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)

        if self.is_collision(new_head):
            self.game_over = True
            if self.score > self.high_score:
                self.high_score = self.score
                self.save_high_score()
            return

        self.snake.insert(0, new_head)
        if new_head == self.food:
            self.score += 10
            self.speed = min(18, 8 + self.score // 40)
            self.food = self.spawn_food()
        else:
            self.snake.pop()

    def is_collision(self, position):
        x, y = position
        if x < 0 or y < 0 or x >= self.grid_size or y >= self.grid_size:
            return True
        if position in self.snake[1:]:
            return True
        return False

    def draw_background(self):
        self.screen.fill((8, 15, 31))
        for x in range(0, self.width, self.cell_size):
            pygame.draw.line(self.screen, (24, 40, 66), (x, 0), (x, self.height))
        for y in range(0, self.height, self.cell_size):
            pygame.draw.line(self.screen, (24, 40, 66), (0, y), (self.width, y))

    def draw_header(self):
        pygame.draw.rect(self.screen, (12, 24, 46), pygame.Rect(0, 0, self.width, 78))
        title = self.title_font.render("SNAKE", True, (248, 250, 252))
        self.screen.blit(title, (24, 8))

        score_text = self.font.render(f"Score: {self.score}", True, (248, 250, 252))
        best_text = self.font.render(f"Best: {self.high_score}", True, (125, 211, 252))
        self.screen.blit(score_text, (24, 46))
        self.screen.blit(best_text, (180, 46))

        hint = self.small_font.render("Arrows / WASD • Space pause • R restart", True, (148, 163, 184))
        self.screen.blit(hint, (360, 50))

    def draw_snake(self):
        for index, segment in enumerate(self.snake):
            x, y = segment
            rect = pygame.Rect(x * self.cell_size, y * self.cell_size + 78, self.cell_size, self.cell_size)
            color = (46, 204, 113) if index == 0 else (34, 197, 94)
            pygame.draw.rect(self.screen, color, rect, border_radius=4)

    def draw_food(self):
        x, y = self.food
        rect = pygame.Rect(x * self.cell_size, y * self.cell_size + 78, self.cell_size, self.cell_size)
        pygame.draw.rect(self.screen, (244, 63, 94), rect, border_radius=4)

    def draw_overlay(self):
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((2, 6, 23, 180))
        self.screen.blit(overlay, (0, 0))

        if self.state == "start":
            title = self.title_font.render("Snake Game", True, (248, 250, 252))
            subtitle = self.font.render("Press Enter or Space to begin", True, (125, 211, 252))
            tip = self.small_font.render("Eat the red food, avoid walls and yourself", True, (226, 232, 240))
            self.screen.blit(title, (self.width // 2 - title.get_width() // 2, self.height // 2 - 90))
            self.screen.blit(subtitle, (self.width // 2 - subtitle.get_width() // 2, self.height // 2 - 20))
            self.screen.blit(tip, (self.width // 2 - tip.get_width() // 2, self.height // 2 + 20))
        elif self.paused:
            title = self.title_font.render("Paused", True, (248, 250, 252))
            subtitle = self.font.render("Press Space to continue", True, (125, 211, 252))
            self.screen.blit(title, (self.width // 2 - title.get_width() // 2, self.height // 2 - 40))
            self.screen.blit(subtitle, (self.width // 2 - subtitle.get_width() // 2, self.height // 2 + 10))
        elif self.game_over:
            title = self.title_font.render("Game Over", True, (248, 250, 252))
            score = self.font.render(f"Score: {self.score}", True, (248, 250, 252))
            best = self.font.render(f"Best: {self.high_score}", True, (125, 211, 252))
            restart = self.small_font.render("Press R or Space to play again", True, (226, 232, 240))
            self.screen.blit(title, (self.width // 2 - title.get_width() // 2, self.height // 2 - 90))
            self.screen.blit(score, (self.width // 2 - score.get_width() // 2, self.height // 2 - 20))
            self.screen.blit(best, (self.width // 2 - best.get_width() // 2, self.height // 2 + 20))
            self.screen.blit(restart, (self.width // 2 - restart.get_width() // 2, self.height // 2 + 60))

    def draw(self):
        self.draw_background()
        self.draw_header()
        self.draw_snake()
        self.draw_food()
        if self.state != "playing" or self.paused or self.game_over:
            self.draw_overlay()
        pygame.display.flip()

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(self.speed)
        pygame.quit()


if __name__ == "__main__":
    game = SnakeGame()
    game.run()








