import os
import json
from datetime import datetime

import pygame, sys
from pygame.locals import *

LEADERBOARD_FILE_PATH = "leaderboard.json"

pygame.init()
fps = 60
fps_clock = pygame.time.Clock()
display_info = pygame.display.Info()
screen_width, screen_height = display_info.current_w, display_info.current_h
screen = pygame.display.set_mode((screen_width, screen_height))

score = 0

score_font = pygame.font.SysFont("Georgia", 30)
gameover_font = pygame.font.SysFont("Georgia", 50)
paused_font = pygame.font.SysFont("Georgia", 50)


BLACK = (0, 0, 0)
LIGHT_GREEN = (178, 250, 167)
RED = (255, 0, 0)


def reset():
    global score, paddle, ball
    paddle = Paddle(screen_width * 0.5, screen_height - 10, 80, 10)
    ball = Ball(10, 10, 10, 10)
    score = 0


class Leaderboard:
    def __init__(self, file_path):
        self.file_path = file_path
        self.leaderboard = self.load_leaderboard()

    def load_leaderboard(self):
        if os.path.exists(self.file_path):
            with open(self.file_path, "r") as f:
                return json.load(f)
        return []
        

    def save_leaderboard(self):
        with open(self.file_path, "w") as f:
            json.dump(self.leaderboard, f)

    def update_leaderboard(self, score: int):
        timestamp = datetime.now().strftime("%d/%m/%Y")
        new_entry = {"date": timestamp, "score": score}
        self.leaderboard.append(new_entry)
        self.save_leaderboard()

    def get_top_scores(self, amount: int):
        sorted_data = sorted(self.leaderboard, key=lambda x: x["score"], reverse=True)
        return sorted_data[:amount]


class Menus:
    def __init__(self):
        pass

    def pause(self):
        screen.fill(BLACK)
        self.leaderboard_menu()
        paused_text = paused_font.render("Paused", False, RED)
        screen.blit(paused_text, ((screen_width - paused_text.get_width()) / 2, (screen_height / 2)))
        pygame.display.flip()
        while True:
            for event in pygame.event.get():
                if event.type == QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == KEYDOWN:
                    if event.key == K_SPACE:
                        return

    def gameover(self):

        screen.fill(BLACK)
        self.leaderboard_menu()
        gameover_text = gameover_font.render("Game Over", True, RED)
        restart_text = score_font.render(f"Press ENTER to restart", True, LIGHT_GREEN)
        score_text = score_font.render(f"Score: {score}", True, LIGHT_GREEN)

        screen.blit(gameover_text, ((screen_width - gameover_text.get_width()) / 2, screen_height * .2 + gameover_text.get_height()))
        screen.blit(restart_text,((screen_width - restart_text.get_width()) / 2, screen_height / 2),)
        screen.blit(score_text,((screen_width - score_text.get_width()) / 2,screen_height / 2 + score_text.get_height()),)

        pygame.display.flip()

        while True:
            for event in pygame.event.get():
                if event.type == QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == KEYDOWN:
                    if event.key == K_RETURN:
                        reset()
                        return

    def leaderboard_menu(self):
        top_scores = leaderboard.get_top_scores(10)

        center_y = screen_height / 2

        spacing = 30
        start_y = center_y - ((10 / 2) * spacing)

        for i, v in enumerate(top_scores):
            leaderboard_text = f"{i+1}. {v['date']} - {v['score']}"
            leaderboard_surface = score_font.render(leaderboard_text, True, LIGHT_GREEN)

            y_offset = start_y + (i * spacing)

            screen.blit(leaderboard_surface, (50, y_offset))


class Paddle:
    def __init__(self, x, y, w, h):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.speed = 0

    def move(self):
        self.x += self.speed
        self.x = max(0, min(self.x, screen_width - self.w))


class Ball:
    def __init__(self, x, y, w, h):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.xspeed = 4
        self.yspeed = 4

    def move(self, ball_rect: pygame.Rect, paddle_rect: pygame.Rect):

        global score

        if self.y >= screen_height - self.h:
            leaderboard.update_leaderboard(score)
            menus.gameover()

        if self.x >= screen_width - self.w or self.x <= 0:
            self.xspeed = -self.xspeed

        if self.y >= screen_height - self.h or self.y <= 0:
            self.yspeed = -self.yspeed
        if ball_rect.colliderect(paddle_rect):
            score += 1

            self.yspeed = -self.yspeed - 0.2
            if self.xspeed > 0:
                self.xspeed += 0.2
            else:
                self.xspeed -= 0.2

            # print(f'{self.yspeed}, {self.xspeed}')

        self.x += self.xspeed
        self.y += self.yspeed


paddle = Paddle(screen_width * 0.5, screen_height - 15, 80, 10)
ball = Ball(10, 10, 10, 10)
menus = Menus()
leaderboard = Leaderboard(LEADERBOARD_FILE_PATH)


while True:
    screen.fill(BLACK)
    for event in pygame.event.get():
        if event.type == QUIT:
            pygame.quit()
            sys.exit()

        if event.type == KEYDOWN:
            if event.key == K_RIGHT:
                paddle.speed = 5

            if event.key == K_LEFT:
                paddle.speed = -5
            if event.key == K_SPACE:
                menus.pause()
        if event.type == KEYUP:
            if event.key == K_LEFT or K_RIGHT:
                paddle.speed = 0

    paddle_rect = pygame.Rect(paddle.x, paddle.y, paddle.w, paddle.h)
    ball_rect = pygame.Rect(ball.x, ball.y, ball.w, ball.h)

    paddle.move()
    ball.move(ball_rect, paddle_rect)

    score_surface = score_font.render(f"Score: {score}", False, RED)
    pygame.draw.rect(screen, LIGHT_GREEN, paddle_rect)
    pygame.draw.rect(screen, LIGHT_GREEN, ball_rect)
    screen.blit(score_surface, (((screen_width - score_surface.get_width()) / 2), 0))

    pygame.display.flip()
    fps_clock.tick(fps)
