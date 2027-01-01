import pygame
import random
import csv

pygame.init() # starts the engine
tools = ["cut", "assemble", "pack"] # the 3 stations on the belt
positions_tools = [80, 320, 560] # x spots where the box stops for each station
screen = pygame.display.set_mode((800, 400)) # game window size
box_image = pygame.image.load("greenbelt.png").convert_alpha()
box_motion = 0 # tracks where the moving belt is
timer = pygame.time.Clock() # controls game speed

font_title = pygame.font.SysFont("trebuchetms", 48, bold=True)
font_game = pygame.font.SysFont("trebuchetms", 28, bold=True)
font_btn = pygame.font.SysFont("trebuchetms", 20, bold=True)
bakery_box = pygame.image.load("bakery_box.png").convert_alpha()
bakery_box = pygame.transform.rotozoom(bakery_box, 0, 0.18) # shrinks the box so it fits on the belt

bakery_bg = pygame.image.load("bakery_bg.png").convert()
bakery_bg = pygame.transform.smoothscale(bakery_bg, (800, 400))
bakery_bg.set_alpha(95) # makes background soft so text stays easy to read

positions_fixes = [40, 290, 540] # left x spots for the 3 fix buttons
money = 100 # starting budget
box_x = 0 # box horizontal position
ticks = 0 # counts total frames
fixes = [
    {"name": "Nudge It", "cost": 3, "risk": 50},
    {"name": "Clear & Oil", "cost": 6, "risk": 20},
    {"name": "New Belt", "cost": 12, "risk": 0}
]
next_station = 0 # index of the station the box is heading to next
is_moving = True # true when belt moves, false when stopped at a station
wait = 0 # counts how long the box has been paused
running = True
station = "" # empty when no jam, holds warning text when jammed


class FactoryError(Exception):
    pass


class JamError(FactoryError): # custom error when a station jams
    pass


def check_belt(station):
    roll = random.randint(1, 3) # 1 in 3 chance to jam
    if roll == 1:
        raise JamError(f"JAM at {station}")


# opens csv file and writes column titles at the top
log_file = open("factory_log.csv", "w", newline="")
writer = csv.writer(log_file)
writer.writerow(["tick", "event_type", "station", "fix_used", "cost", "success", "money_after"])


while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            print(event.pos)

            # only lets you click fix buttons after warning has shown for 150 ticks
            if station != "" and wait >= 150:
                for i in range(len(fixes)):
                    btn_rect = pygame.Rect(positions_fixes[i], 215, 220, 55) # invisible hitbox for button i
                    if btn_rect.collidepoint(event.pos):
                        money = money - fixes[i]['cost'] # pay for the fix even if it fails

                        roll = random.randint(1, 100)
                        worked = roll > fixes[i]['risk'] # true if roll beats the failure risk
                        if worked:
                            station = "" # clears the jam
                            wait = 0
                        # saves this repair attempt to the csv
                        writer.writerow(
                            [ticks, "jam_fix", tools[next_station], fixes[i]['name'], fixes[i]['cost'], worked, money])

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE: # backup key to clear jam while testing
                station = ""

    screen.fill((255, 248, 235)) # cream background color
    screen.blit(bakery_bg, (0, 0))

    # draws two belt pieces side by side so it loops smoothly
    greenbelt = screen.blit(box_image, (box_motion, 100))
    greenbelt2 = screen.blit(box_image, (box_motion - box_image.get_width(), 100))
    bakery_box1 = screen.blit(bakery_box, (box_x, 80))

    title_text = font_title.render("Pastel Factory", True, (120, 85, 70))
    screen.blit(title_text, (20, 12))

    # tick counter box on bottom left
    pygame.draw.rect(screen, (170, 220, 200), (20, 300, 170, 50), border_radius=15)
    tick_text = font_game.render(f"Tick: {ticks}", True, (120, 85, 70))
    screen.blit(tick_text, tick_text.get_rect(center=(105, 325)))

    # money box on bottom right
    pygame.draw.rect(screen, (255, 235, 175), (610, 300, 170, 50), border_radius=15)
    money_text = font_game.render(f"Money: ${money}", True, (120, 85, 70))
    screen.blit(money_text, money_text.get_rect(center=(695, 325)))

    box_motion += 2
    ticks += 1
    if box_motion >= box_image.get_width():
        box_motion = 0 # resets belt loop back to start
    if is_moving == True:
        box_x += 2
        wait = 0

    # when box exits the right side, reset it and earn $15
    if box_x >= 800:
        box_x = 0 - bakery_box.get_width()
        is_moving = True
        money += 15
        wait = 0
        writer.writerow([ticks, "box_complete", "all", "none", 0, True, money])

    # when box hits the next station spot, pause and check for a jam
    elif box_x == positions_tools[next_station]:
        is_moving = False
        if wait == 0: # only roll for a jam on the first frame it stops
            try:
                check_belt(tools[next_station])
            except JamError as problem:
                station = str(problem)

        wait += 1
        if station != "":
            # red warning banner at the bottom middle
            pygame.draw.rect(screen, (255, 190, 180), (240, 290, 340, 65), border_radius=15)
            jam_text = font_game.render(f"WARNING: {station}", True, (120, 85, 70))
            screen.blit(jam_text, jam_text.get_rect(center=(410, 322)))
            if wait >= 150: # show the 3 purple fix buttons after a short pause
                for i in range(len(fixes)):
                    pygame.draw.rect(screen, (220, 200, 245), (positions_fixes[i], 215, 220, 55), border_radius=12)
                    btn_text = font_btn.render(f"{fixes[i]['name']} (${fixes[i]['cost']}, {fixes[i]['risk']}%)", True,
                                               (120, 85, 70))
                    screen.blit(btn_text, btn_text.get_rect(center=(positions_fixes[i] + 110, 242)))

    # once normal pause finishes with no jam, move to next station
    if wait == 100 and station == "":
        is_moving = True
        next_station += 1

    if next_station == len(positions_tools):
        next_station = 0 # loop back to first station

    # centers each station name right over where the box stops
    for i in range(len(tools)):
        label = font_game.render(tools[i], True, (120, 85, 70))
        middle = positions_tools[i] + bakery_box.get_width() // 2
        screen.blit(label, label.get_rect(center=(middle, 78)))

    timer.tick(100) # caps at 100 frames per second
    pygame.display.flip() # updates everything on screen

log_file.close() # saves and closes the csv when game ends
