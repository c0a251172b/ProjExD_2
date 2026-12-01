import os
import random
import sys
import pygame as pg

import time


WIDTH, HEIGHT = 1100, 650
DELTA = {
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, +5),
    pg.K_LEFT: (-5, 0),
    pg.K_RIGHT: (+5, 0)
    }
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def check_bound(rct: pg.Rect) -> tuple[bool, bool]:

    """
    引数：こうかとんRect or 爆弾Rect (Surfaceじゃないよ)
    戻り値：タプル（横方向判定結果、縦方向判定結果）
    画面内ならTrue、画面外ならFalse
    """

    yoko, tate = True, True
    if rct.left < 0 or WIDTH < rct.right:
        yoko = False
    if rct.top < 0 or HEIGHT < rct.bottom:
        tate = False
    return yoko, tate

def gameover(screen: pg.Surface) -> None:
    over_surf = pg.Surface((WIDTH, HEIGHT))
    over_surf.fill((0,0,0))
    over_surf.set_alpha(180)

    font = pg.font.Font(None, 72)
    text = font.render("Game Over", True, (255,255,255))
    text_rct = text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
    over_surf.blit(text, text_rct)

    normal_img = pg.transform.rotozoom(pg.image.load("fig/8.png"), 0, 0.9)
    normal_rct = normal_img.get_rect(center=(WIDTH // 3, HEIGHT // 2))
    over_surf.blit(normal_img, normal_rct)

    cry_img = pg.transform.rotozoom(pg.image.load("fig/8.png"), 0, 0.9)
    cry_rct = cry_img.get_rect(center=(WIDTH * 2 // 3, HEIGHT // 2))
    over_surf.blit(cry_img, cry_rct)

    screen.blit(over_surf, (0,0))
    pg.display.update()
    time.sleep(5)


def make_bomb_imgs() -> tuple[list[pg.Surface], list[int]]:
    bb_imgs = []
    for r in range(1,11):
        img = pg.Surface((20 * r, 20 * r))
        img.fill((0,0,0))
        pg.draw.circle(img, (255,0,0), (10*r, 10*r), 10*r)
        img.set_colorkey((0,0,0))
        bb_imgs.append(img)

    bb_accs = list(range(1,11))
    return bb_imgs, bb_accs


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    
    # kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)

    kk_img_left = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_img_right = pg.transform.flip(kk_img_left, True, False)

    kk_imgs = {
        "right": kk_img_right,
        "left": kk_img_left,
        "up": pg.transform.rotate(kk_img_left, -90),
        "down": pg.transform.rotate(kk_img_left, 90),
        "up_right": pg.transform.rotate(kk_img_right, 45),
        "down_right": pg.transform.rotate(kk_img_right, -45),
        "up_left": pg.transform.rotate(kk_img_left, -45),
        "down_left": pg.transform.rotate(kk_img_left, 45),
    }
    kk_img = kk_imgs["right"]

    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    # bb_img = pg.Surface((20,20))
    # pg.draw.circle(bb_img, (255,0,0), (10,10), 10)
    # bb_img.set_colorkey((0,0,0))
    # bb_rct = bb_img.get_rect()

    bb_imgs, bb_accs = make_bomb_imgs()
    bb_img = bb_imgs[0]
    bb_rct = bb_img.get_rect()

    # kk_rct.centerx = random.randint(0, WIDTH)
    # bb_rct.centery = random.randint(0, HEIGHT)

    bb_x = random.randint(0, WIDTH)
    bb_y = random.randint(0, HEIGHT)
    bb_rct.center = bb_x, bb_y

    vx, vy = +5, +5
    clock = pg.time.Clock()
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return

        # if kk_rct.colliderect(bb_rct):
        #     print("ゲームオーバー")
        #     return
        
        idx = min(tmr // 500, 9)
        bb_img = bb_imgs[idx]
        bb_rct.width = bb_img.get_rect().width
        bb_rct.height = bb_img.get_rect().height
        avx = vx * bb_accs[idx]
        avy = vy * bb_accs[idx]


        if kk_rct.colliderect(bb_rct):
            gameover(screen)
            return
        
        screen.blit(bg_img, [0, 0])

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        # if key_lst[pg.K_UP]:
        #     sum_mv[1] -= 5
        # if key_lst[pg.K_DOWN]:
        #     sum_mv[1] += 5
        # if key_lst[pg.K_LEFT]:
        #     sum_mv[0] -= 5
        # if key_lst[pg.K_RIGHT]:
        #     sum_mv[0] += 5

        for key, mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]
            

        kk_rct.move_ip(sum_mv)

        if sum_mv[0] > 0 and sum_mv[1] < 0:
            kk_img = kk_imgs["up_right"]
        elif sum_mv[0] > 0 and sum_mv[1] > 0:
            kk_img = kk_imgs["down_right"]
        elif sum_mv[0] < 0 and sum_mv[1] < 0:
            kk_img = kk_imgs["up_left"]
        elif sum_mv[0] < 0 and sum_mv[1] > 0:
            kk_img = kk_imgs["down_left"]
        elif sum_mv[0] > 0:
            kk_img = kk_imgs["right"]
        elif sum_mv[0] < 0:
            kk_img = kk_imgs["left"]
        elif sum_mv[1] < 0:
            kk_img = kk_imgs["up"]
        elif sum_mv[1] > 0:
            kk_img = kk_imgs["down"]

        kk_rct = kk_img.get_rect(center=kk_rct.center)


        if check_bound(kk_rct) != (True, True):
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])
        screen.blit(kk_img, kk_rct)

        # bb_rct.move_ip(vx, vy)
        bb_rct.move_ip(avx, avy)

        yoko, tate = check_bound(bb_rct)
        if not yoko:
            vx *= -1
        if not tate:
            vy *= -1
        screen.blit(bb_img, bb_rct)
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
