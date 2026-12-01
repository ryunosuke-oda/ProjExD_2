import os
import pygame as pg
import random
import sys
import time


WIDTH, HEIGHT = 1100, 650
DELTA = {
    pg.K_UP:(0, -5), 
    pg.K_DOWN:(0, +5), 
    pg.K_LEFT:(-5, 0), 
    pg.K_RIGHT:(+5, 0)
    }#辞書作成
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(rct: pg.Rect):
    """
    引数：こうかとんRect or 爆弾Rect (not Surfase)
    戻り値：タプル(横方向判定結果, 縦方向判定結果)
    画面内ならTrue,画面外ならFalse
    """
    yoko, tate = True, True
    if rct.left < 0 or WIDTH < rct.right:  # 横方向のはみだし判定
        yoko = False
    if rct.top < 0 or HEIGHT < rct.bottom:  # 横方向のはみだし判定
        tate = False
    return yoko, tate


def gameover(screen: pg.Surface) -> None:
    """
    引数：screen
    戻り値：なし
    こうかとんが爆弾と衝突した際に、画面を暗くしてGameOverを表示する
    """
    black_sfc = pg.Surface((WIDTH, HEIGHT))
    pg.draw.rect(black_sfc, (0, 0, 0), pg.Rect(0, 0, WIDTH, HEIGHT))  # 黒背景の作成

    black_sfc.set_alpha(200)  # 透明度の設定
    
    fonto = pg.font.Font(None, 80)
    txt = fonto.render("Game Over", True, (255, 255, 255))  # 表示用のGame Overを作成
    txt_rect = txt.get_rect(center=(WIDTH / 2, HEIGHT / 2))
    black_sfc.blit(txt, txt_rect)

    gokk_img = pg.image.load("fig/8.png")  # 画像のロード
    gokk_rct1 = gokk_img.get_rect(center=(WIDTH / 2 + 200, HEIGHT / 2))  # Game Overの右に来るように位置を調整
    gokk_rct2 = gokk_img.get_rect(center=(WIDTH / 2 - 200, HEIGHT / 2))  # Game Overの左に来るように位置を調整
    black_sfc.blit(gokk_img, gokk_rct1)
    black_sfc.blit(gokk_img, gokk_rct2)

    screen.blit(black_sfc, [0, 0])

    pg.display.update()
    time.sleep(5)


def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    引数：なし
    戻り値：bb_imgsとbb_accsの2つのリスト
    10段階の大きさを変えた爆弾Surfaceのリストと加速度のリストを作成する
    """
    bb_imgs = []
    for r in range(1, 11):  #10段階
        bb_img = pg.Surface((20*r, 20*r))
        pg.draw.circle(bb_img, (255, 0, 0), (10*r, 10*r), 10*r)  #各段階ごとの爆弾の大きさ
        bb_imgs.append(bb_img)
    bb_accs = [a for a in range(1, 11)]  #10段階
    return bb_imgs, bb_accs


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    bb_img = pg.Surface((20, 20))  # 空のSurfaceの作成
    pg.draw.circle(bb_img, (255, 0, 0), (10, 10), 10)  # 赤い円の描画
    #bb_img.set_colorkey((0, 0, 0))  # 爆弾周りの黒色を透過
    bb_rct = bb_img.get_rect()  # 爆弾rectの取得
    bb_rct.centerx = random.randint(0, WIDTH)  # 爆弾の初期横座標
    bb_rct.centery = random.randint(0, HEIGHT)  # 爆弾の初期縦座標
    vx, vy = +5, +5  # 爆弾の速度

    clock = pg.time.Clock()
    tmr = 0
    bb_imgs, bb_accs = init_bb_imgs()
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return

        if kk_rct.colliderect(bb_rct):
            gameover(screen)
            return "Game Over"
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
        for key, move in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += move[0]  #縦移動
                sum_mv[1] += move[1]  #横移動
        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True, True):  # 画面端についたかの確認
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])  # 更新前の位置に戻す

        screen.blit(kk_img, kk_rct)
        bb_rct.move_ip(vx, vy)  # 爆弾移動
        yoko, tate = check_bound(bb_rct)
        if not yoko:  # 横方向のはみだし判定
            vx *= -1  # vxの符号を反転
        if not tate:  # 縦方向のはみだし判定
            vy *= -1  # vyの符号を反転

        index = min(tmr//500, 9)
        avx = vx*bb_accs[index]  # x方向の時間経過に応じた速度
        avy = vy*bb_accs[index]  # y方向の時間経過に応じた速度
        bb_img = bb_imgs[index]  # 画像の選択
        bb_img.set_colorkey((0, 0, 0))  # 画像周りの黒色を削除

        bb_rct.width = bb_img.get_rect().width  # 変更後の画像に幅を合わせる
        bb_rct.height = bb_img.get_rect().height  # 変更後の画像に高さを合わせる

        bb_rct.move_ip(avx, avy)

        screen.blit(bb_img, bb_rct)  # 爆弾の描画
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
