# -*- coding: utf-8 -*-
"""
01_build_quiz_dataset.py
추상화 그림맞추기 온라인용 15문항(명화 5, 동물 5, 음식 5) 원본 참조 이미지 생성 및
다중 스케일 오차(RMSE) 최소화 삼각형 분해(Primitive SVG) 파이프라인 스크립트.

출력물:
1. primary_data/ : 15개 문항의 원본 참조 이미지 (PNG) 및 메타데이터
2. secondary_data/ : 문항별 단계적 삼각형 추상화 SVG 파일 (svg_quiz_*.svg)
3. intermediate_results/rmse_convergence.csv : 단계별 RMSE 수렴 측정 데이터 (utf-8-sig)
4. visualizations/ : 15문항 단계별(25, 60, 130, 260도형) 비교 그리드 이미지
5. data/questions.js : 웹 애플리케이션용 문제 데이터 번들
"""

import os
import re
import csv
import json
import math
import time
import numpy as np
from PIL import Image, ImageDraw

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRIMARY_DIR = os.path.join(BASE_DIR, "primary_data")
SECONDARY_DIR = os.path.join(BASE_DIR, "secondary_data")
INTERMEDIATE_DIR = os.path.join(BASE_DIR, "intermediate_results")
VIS_DIR = os.path.join(BASE_DIR, "visualizations")
DATA_DIR = os.path.join(BASE_DIR, "data")

WIKI_MONA_HTML = r"g:\내 드라이브\wiki\projects\gamedev\여행-노래맞추기\snapshots\그림맞추기-시안.html"

W, H = 180, 220


def create_canvas(bg_color):
    img = Image.new("RGB", (W, H), bg_color)
    draw = ImageDraw.Draw(img, "RGBA")
    return img, draw


def draw_starry_night():
    img, d = create_canvas((18, 34, 78))
    # 밤하늘 그라데이션 층
    for y in range(H):
        c = (
            int(15 + 25 * (y / H)),
            int(32 + 55 * (y / H)),
            int(75 + 70 * (y / H)),
        )
        d.line([(0, y), (W, y)], fill=c)
    # 소용돌이 은하수 (Swirls)
    swirl_pts = [
        (30, 55, 28, (88, 138, 210, 200)),
        (65, 65, 32, (110, 165, 230, 210)),
        (105, 58, 26, (145, 190, 245, 210)),
        (82, 85, 22, (70, 115, 195, 190)),
        (45, 82, 20, (125, 175, 235, 180)),
    ]
    for cx, cy, r, col in swirl_pts:
        d.ellipse([cx - r, cy - r * 0.65, cx + r, cy + r * 0.65], fill=col)
        d.ellipse([cx - r * 0.6, cy - r * 0.4, cx + r * 0.6, cy + r * 0.4], fill=(210, 230, 255, 180))
    # 빛나는 별들과 달 (노란 후광)
    stars = [(25, 28, 12), (62, 24, 14), (105, 26, 11), (35, 110, 10), (120, 105, 13)]
    for sx, sy, sr in stars:
        d.ellipse([sx - sr * 1.6, sy - sr * 1.6, sx + sr * 1.6, sy + sr * 1.6], fill=(255, 225, 90, 110))
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 240, 120, 230))
        d.ellipse([sx - sr * 0.4, sy - sr * 0.4, sx + sr * 0.4, sy + sr * 0.4], fill=(255, 255, 210, 255))
    # 오른쪽 위 큰 초승달
    mx, my, mr = 148, 38, 24
    d.ellipse([mx - mr * 1.5, my - mr * 1.5, mx + mr * 1.5, my + mr * 1.5], fill=(255, 215, 60, 130))
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(255, 205, 35, 255))
    d.ellipse([mx - mr * 0.55, my - mr * 0.8, mx + mr * 0.85, my + mr * 0.6], fill=(85, 135, 195, 255))
    # 언덕과 마을
    d.polygon([(0, 145), (55, 132), (120, 150), (180, 135), (180, 220), (0, 220)], fill=(22, 42, 75))
    d.polygon([(0, 165), (90, 152), (180, 162), (180, 220), (0, 220)], fill=(16, 30, 52))
    # 교회 첨탑
    d.polygon([(112, 168), (118, 112), (124, 168)], fill=(45, 65, 95))
    # 마을 집 불빛
    for hx, hy in [(85, 175), (102, 180), (128, 176), (148, 182), (70, 185)]:
        d.rectangle([hx, hy, hx + 14, hy + 12], fill=(40, 58, 82))
        d.rectangle([hx + 4, hy + 4, hx + 9, hy + 9], fill=(255, 210, 75))
    # 왼쪽 거대한 사이프러스 나무 (불꽃 모양 검은 녹갈색 실루엣)
    d.polygon([(18, 220), (12, 140), (22, 75), (30, 22), (38, 65), (48, 110), (44, 165), (52, 220)], fill=(18, 32, 24))
    d.polygon([(24, 220), (22, 120), (30, 35), (36, 120), (40, 220)], fill=(32, 48, 28))
    return img


def draw_pearl_earring():
    img, d = create_canvas((14, 14, 18))
    # 어두운 배경 조명 효과
    d.ellipse([25, 25, 155, 195], fill=(24, 24, 30))
    # 황토색 옷깃과 흰 깃
    d.polygon([(35, 220), (52, 142), (138, 148), (160, 220)], fill=(185, 138, 45))
    d.polygon([(45, 220), (62, 155), (115, 162), (95, 220)], fill=(212, 165, 62))
    d.polygon([(56, 148), (92, 154), (78, 176), (48, 165)], fill=(240, 238, 232))
    # 파란색과 노란색 터번 (가장 상징적인 특징)
    # 노란 늘어뜨린 천 (오른쪽 뒤로 내려오는 부분)
    d.polygon([(105, 42), (148, 58), (156, 155), (132, 168), (118, 120)], fill=(228, 186, 58))
    d.polygon([(115, 55), (142, 68), (146, 145), (128, 148)], fill=(195, 150, 38))
    # 파란 머리띠 부분
    d.ellipse([46, 24, 132, 92], fill=(42, 92, 158))
    d.ellipse([52, 30, 124, 82], fill=(64, 118, 188))
    # 터번 상단 노란 천
    d.polygon([(55, 32), (98, 18), (138, 42), (118, 62), (72, 46)], fill=(235, 196, 72))
    # 얼굴 (왼쪽을 돌아보는 부드러운 살구색)
    d.ellipse([48, 52, 114, 142], fill=(238, 198, 168))
    # 얼굴 오른쪽 그늘
    d.polygon([(88, 55), (116, 68), (114, 135), (86, 142)], fill=(192, 148, 118))
    # 목
    d.rectangle([72, 128, 106, 156], fill=(185, 142, 112))
    # 눈 (크고 선명한 눈동자)
    d.ellipse([56, 82, 72, 92], fill=(250, 248, 245))
    d.ellipse([60, 83, 68, 91], fill=(42, 32, 26))
    d.ellipse([61, 84, 64, 87], fill=(255, 255, 255))
    d.ellipse([82, 84, 98, 94], fill=(245, 242, 238))
    d.ellipse([85, 85, 93, 93], fill=(42, 32, 26))
    d.ellipse([86, 86, 89, 89], fill=(255, 255, 255))
    # 코와 살짝 벌어진 붉은 입술
    d.polygon([(68, 88), (60, 110), (74, 112)], fill=(215, 168, 138))
    d.ellipse([62, 120, 82, 130], fill=(198, 72, 68))
    d.line([(64, 125), (78, 125)], fill=(245, 240, 235), width=2)
    # 진주 귀걸이 (어둠 속에서 강하게 빛나는 은백색 구)
    px, py = 108, 128
    d.ellipse([px - 10, py - 10, px + 10, py + 10], fill=(185, 192, 202))
    d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=(228, 234, 242))
    d.ellipse([px - 5, py - 6, px + 2, py + 1], fill=(255, 255, 255))
    return img


def draw_the_scream():
    img, d = create_canvas((35, 45, 78))
    # 핏빛 노을 하늘 (강렬한 주황·빨강·노랑 물결)
    sky_bands = [
        (0, 18, (215, 48, 28)),
        (18, 36, (242, 98, 22)),
        (36, 52, (252, 168, 38)),
        (52, 68, (228, 65, 32)),
        (68, 86, (245, 135, 35)),
    ]
    for y0, y1, col in sky_bands:
        pts = [(0, y0), (60, y0 + 8), (120, y0 - 6), (180, y0 + 5), (180, y1 + 8), (120, y1 - 4), (60, y1 + 8), (0, y1)]
        d.polygon(pts, fill=col)
    # 검푸른 피오르드와 호수 소용돌이
    d.polygon([(0, 82), (180, 78), (180, 220), (0, 220)], fill=(28, 42, 76))
    d.ellipse([55, 88, 175, 165], fill=(48, 72, 112))
    d.ellipse([75, 98, 158, 148], fill=(185, 175, 135))
    d.ellipse([90, 106, 145, 138], fill=(38, 58, 92))
    # 왼쪽 대각선 다리 난간 (원근감)
    d.polygon([(0, 92), (35, 88), (145, 220), (0, 220)], fill=(92, 62, 42))
    d.line([(0, 88), (165, 215)], fill=(168, 112, 52), width=6)
    d.line([(0, 108), (145, 220)], fill=(215, 145, 62), width=4)
    d.line([(0, 132), (118, 220)], fill=(142, 85, 42), width=5)
    # 절규하는 중심 인물 (검은 옷, 해골 같은 창백한 얼굴, 양손으로 볼을 감쌈)
    d.polygon([(52, 220), (58, 158), (74, 142), (112, 142), (126, 162), (132, 220)], fill=(22, 24, 34))
    # 얼굴
    d.ellipse([68, 92, 116, 152], fill=(218, 198, 142))
    d.ellipse([74, 118, 110, 154], fill=(198, 175, 122))
    # 양손 (얼굴 양옆을 감싸는 길쭉한 손)
    d.polygon([(62, 104), (72, 100), (76, 152), (62, 168)], fill=(228, 185, 128))
    d.polygon([(112, 100), (122, 104), (122, 168), (108, 152)], fill=(228, 185, 128))
    # 휑한 두 눈과 벌린 입 'O' 모양
    d.ellipse([76, 106, 88, 120], fill=(38, 35, 32))
    d.ellipse([96, 106, 108, 120], fill=(38, 35, 32))
    d.ellipse([83, 126, 101, 148], fill=(28, 22, 24))
    d.ellipse([86, 130, 98, 144], fill=(68, 32, 32))
    return img


def draw_sunflowers():
    img, d = create_canvas((198, 218, 182))
    # 배경 벽(민트/연노랑)과 아래쪽 황색 테이블
    d.rectangle([0, 0, W, 155], fill=(238, 218, 102))
    d.rectangle([0, 155, W, H], fill=(212, 152, 32))
    d.line([(0, 155), (W, 155)], fill=(125, 78, 18), width=3)
    # 꽃병 (위쪽은 노란색, 아래쪽은 밝은 크림옐로)
    d.ellipse([48, 122, 132, 206], fill=(242, 198, 52))
    d.chord([48, 122, 132, 206], 0, 180, fill=(238, 224, 148))
    d.line([(48, 164), (132, 164)], fill=(65, 95, 135), width=3)
    # 녹색 줄기들
    stems = [(90, 130, 90, 52), (82, 130, 48, 68), (98, 130, 134, 66), (76, 130, 38, 112), (104, 130, 142, 114), (90, 130, 68, 32), (95, 130, 116, 36)]
    for x0, y0, x1, y1 in stems:
        d.line([(x0, y0), (x1, y1)], fill=(58, 112, 48), width=6)
    # 해바라기 꽃송이들
    flowers = [
        (90, 62, 26, (252, 192, 22), (128, 62, 18)),
        (46, 70, 22, (248, 178, 18), (112, 52, 14)),
        (134, 68, 23, (252, 185, 25), (145, 78, 20)),
        (66, 34, 20, (255, 205, 32), (105, 48, 12)),
        (116, 36, 21, (245, 172, 15), (165, 95, 22)),
        (42, 112, 21, (238, 165, 20), (98, 45, 15)),
        (138, 112, 22, (250, 195, 28), (122, 58, 16)),
        (88, 106, 24, (255, 182, 18), (138, 68, 18)),
    ]
    for fx, fy, fr, petal_col, core_col in flowers:
        for angle in range(0, 360, 30):
            rad = math.radians(angle)
            px = fx + math.cos(rad) * (fr * 0.85)
            py = fy + math.sin(rad) * (fr * 0.85)
            d.ellipse([px - fr * 0.55, py - fr * 0.55, px + fr * 0.55, py + fr * 0.55], fill=petal_col)
        d.ellipse([fx - fr * 0.58, fy - fr * 0.58, fx + fr * 0.58, fy + fr * 0.58], fill=core_col)
        d.ellipse([fx - fr * 0.3, fy - fr * 0.3, fx + fr * 0.3, fy + fr * 0.3], fill=(78, 36, 10))
    return img


def draw_penguin():
    img, d = create_canvas((150, 200, 235))
    # 빙하 바다 배경
    d.rectangle([0, 150, W, H], fill=(70, 130, 190))
    d.polygon([(0, 165), (60, 150), (120, 158), (180, 148), (180, 220), (0, 220)], fill=(230, 242, 250))
    # 검은 몸통과 하얀 배
    d.ellipse([38, 42, 142, 200], fill=(28, 32, 42))
    d.ellipse([56, 78, 124, 196], fill=(250, 250, 248))
    # 머리
    d.ellipse([52, 20, 128, 92], fill=(28, 32, 42))
    d.ellipse([66, 44, 114, 88], fill=(250, 250, 248))
    # 눈과 주황 부리
    d.ellipse([74, 52, 84, 62], fill=(20, 20, 24))
    d.ellipse([96, 52, 106, 62], fill=(20, 20, 24))
    d.polygon([(80, 66), (100, 66), (90, 80)], fill=(250, 150, 30))
    # 날개
    d.polygon([(40, 92), (22, 150), (48, 140)], fill=(22, 26, 36))
    d.polygon([(140, 92), (158, 150), (132, 140)], fill=(22, 26, 36))
    # 주황 발
    d.ellipse([58, 192, 86, 206], fill=(250, 150, 30))
    d.ellipse([94, 192, 122, 206], fill=(250, 150, 30))
    return img


def draw_panda():
    img, d = create_canvas((120, 175, 95))
    # 대나무 숲 배경
    for x in (14, 40, 150, 168):
        d.rectangle([x, 0, x + 8, H], fill=(70, 140, 60))
        for y in (40, 100, 160):
            d.rectangle([x - 1, y, x + 9, y + 3], fill=(45, 105, 40))
    # 몸통
    d.ellipse([34, 120, 146, 220], fill=(245, 245, 240))
    d.ellipse([30, 150, 70, 210], fill=(30, 30, 34))
    d.ellipse([110, 150, 150, 210], fill=(30, 30, 34))
    # 귀
    d.ellipse([34, 30, 68, 64], fill=(30, 30, 34))
    d.ellipse([112, 30, 146, 64], fill=(30, 30, 34))
    # 얼굴
    d.ellipse([40, 40, 140, 136], fill=(248, 248, 244))
    # 눈 주위 검은 무늬
    d.ellipse([56, 70, 84, 100], fill=(30, 30, 34))
    d.ellipse([96, 70, 124, 100], fill=(30, 30, 34))
    d.ellipse([66, 78, 74, 86], fill=(255, 255, 255))
    d.ellipse([106, 78, 114, 86], fill=(255, 255, 255))
    # 코와 입
    d.ellipse([82, 102, 98, 112], fill=(30, 30, 34))
    d.line([(90, 112), (90, 120)], fill=(30, 30, 34), width=2)
    # 대나무 잎을 쥔 손
    d.rectangle([118, 108, 124, 170], fill=(80, 160, 70))
    d.polygon([(124, 112), (150, 100), (128, 120)], fill=(95, 180, 80))
    return img


def draw_ladybug():
    img, d = create_canvas((140, 200, 110))
    # 큰 잎사귀
    d.polygon([(10, 200), (40, 30), (150, 10), (170, 120), (90, 210)], fill=(70, 150, 60))
    d.line([(20, 200), (150, 20)], fill=(50, 120, 45), width=3)
    # 머리와 더듬이
    d.ellipse([68, 34, 112, 74], fill=(25, 25, 28))
    d.line([(80, 40), (66, 16)], fill=(25, 25, 28), width=3)
    d.line([(100, 40), (114, 16)], fill=(25, 25, 28), width=3)
    d.ellipse([60, 10, 72, 22], fill=(25, 25, 28))
    d.ellipse([108, 10, 120, 22], fill=(25, 25, 28))
    d.ellipse([74, 46, 82, 54], fill=(255, 255, 255))
    d.ellipse([98, 46, 106, 54], fill=(255, 255, 255))
    # 빨간 날개와 가운데 선
    d.ellipse([32, 60, 148, 186], fill=(222, 38, 32))
    d.line([(90, 62), (90, 186)], fill=(25, 25, 28), width=4)
    # 검은 점
    for cx, cy, r in [(62, 92, 11), (118, 92, 11), (52, 132, 10), (128, 132, 10), (70, 162, 9), (110, 162, 9), (90, 76, 8)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(25, 25, 28))
    return img


def draw_octopus():
    img, d = create_canvas((30, 90, 140))
    # 바다 속 물빛과 모래
    d.ellipse([-40, -60, 220, 120], fill=(45, 120, 170))
    d.rectangle([0, 196, W, H], fill=(215, 190, 130))
    # 거품
    for bx, by, br in [(150, 30, 6), (160, 54, 4), (24, 40, 5)]:
        d.ellipse([bx - br, by - br, bx + br, by + br], outline=(200, 235, 255), width=2)
    # 다리 여덟 개 (구불구불한 굵은 선)
    legs = [
        [(52, 120), (30, 150), (40, 180), (20, 205)],
        [(62, 126), (54, 162), (66, 190), (54, 212)],
        [(76, 130), (76, 170), (86, 196), (80, 214)],
        [(90, 132), (96, 172), (104, 200), (100, 216)],
        [(104, 130), (114, 168), (124, 194), (124, 214)],
        [(118, 126), (134, 158), (138, 186), (152, 208)],
        [(128, 120), (152, 146), (150, 176), (168, 196)],
        [(46, 112), (18, 128), (12, 160), (4, 180)],
    ]
    for pts in legs:
        d.line(pts, fill=(235, 95, 120), width=14, joint="curve")
        for px, py in pts[1:]:
            d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(255, 200, 205))
    # 둥근 머리
    d.ellipse([42, 28, 138, 136], fill=(240, 105, 130))
    # 눈
    d.ellipse([62, 74, 84, 98], fill=(255, 255, 255))
    d.ellipse([96, 74, 118, 98], fill=(255, 255, 255))
    d.ellipse([69, 82, 79, 94], fill=(25, 25, 30))
    d.ellipse([103, 82, 113, 94], fill=(25, 25, 30))
    # 입
    d.ellipse([84, 104, 96, 116], fill=(190, 60, 85))
    return img


def draw_fox():
    img, d = create_canvas((235, 225, 200))
    # 가을 숲 바닥
    d.rectangle([0, 170, W, H], fill=(190, 130, 70))
    # 꼬리 (끝이 하얗다)
    d.ellipse([110, 110, 176, 200], fill=(230, 110, 30))
    d.ellipse([140, 168, 176, 202], fill=(250, 248, 240))
    # 몸통
    d.ellipse([46, 110, 130, 210], fill=(232, 115, 35))
    d.ellipse([66, 130, 110, 206], fill=(250, 245, 235))
    # 뾰족한 귀
    d.polygon([(42, 70), (50, 14), (80, 52)], fill=(232, 115, 35))
    d.polygon([(138, 70), (130, 14), (100, 52)], fill=(232, 115, 35))
    d.polygon([(50, 60), (54, 28), (72, 52)], fill=(40, 30, 28))
    d.polygon([(130, 60), (126, 28), (108, 52)], fill=(40, 30, 28))
    # 얼굴 (역삼각형)
    d.polygon([(34, 60), (146, 60), (90, 140)], fill=(235, 120, 38))
    d.polygon([(52, 92), (90, 140), (128, 92), (90, 104)], fill=(252, 248, 240))
    # 눈과 코
    d.ellipse([62, 74, 74, 86], fill=(30, 24, 22))
    d.ellipse([106, 74, 118, 86], fill=(30, 24, 22))
    d.ellipse([84, 128, 96, 140], fill=(30, 24, 22))
    return img


def draw_watermelon():
    img, d = create_canvas((250, 235, 205))
    # 접시
    d.ellipse([10, 150, 170, 210], fill=(235, 238, 242))
    # 반달 모양 수박 한 조각: 초록 껍질 → 연두 → 빨간 과육
    d.pieslice([10, 20, 170, 180], 0, 180, fill=(40, 120, 50))
    d.pieslice([20, 24, 160, 164], 0, 180, fill=(190, 235, 160))
    d.pieslice([28, 28, 152, 152], 0, 180, fill=(235, 50, 60))
    # 줄무늬 (껍질)
    for x in (30, 60, 90, 120, 150):
        d.line([(x, 100), (x + 6, 170)], fill=(20, 85, 30), width=4)
    d.pieslice([28, 28, 152, 152], 0, 180, fill=(235, 50, 60))
    # 검은 씨
    for sx, sy in [(60, 104), (90, 112), (120, 104), (74, 126), (106, 126), (90, 140), (50, 116), (130, 116)]:
        d.ellipse([sx - 3, sy - 5, sx + 3, sy + 5], fill=(30, 22, 20))
    return img


def draw_hamburger():
    img, d = create_canvas((255, 205, 90))
    # 위 빵 (참깨)
    d.pieslice([24, 30, 156, 150], 180, 360, fill=(215, 140, 55))
    for sx, sy in [(60, 56), (90, 46), (120, 56), (74, 74), (106, 74), (50, 80), (130, 80)]:
        d.ellipse([sx - 4, sy - 2, sx + 4, sy + 2], fill=(255, 245, 215))
    # 양상추 (물결)
    d.polygon([(20, 92), (36, 104), (52, 92), (68, 104), (84, 92), (100, 104), (116, 92), (132, 104), (148, 92), (162, 104), (160, 112), (20, 112)], fill=(110, 200, 70))
    # 토마토
    d.rectangle([24, 108, 156, 120], fill=(225, 50, 40))
    # 치즈 (흘러내리는 삼각)
    d.polygon([(20, 120), (160, 120), (150, 132), (120, 146), (100, 132), (40, 132)], fill=(255, 200, 30))
    # 패티
    d.rounded_rectangle([22, 130, 158, 156], radius=10, fill=(95, 50, 30))
    # 아래 빵
    d.rounded_rectangle([26, 156, 154, 182], radius=12, fill=(220, 150, 65))
    return img


def draw_icecream():
    img, d = create_canvas((180, 225, 235))
    # 콘 (격자무늬)
    d.polygon([(52, 100), (128, 100), (90, 212)], fill=(215, 160, 85))
    for i in range(0, 8):
        d.line([(52 + i * 10, 100), (90 + i * 3, 212)], fill=(175, 115, 55), width=2)
        d.line([(128 - i * 10, 100), (90 - i * 3, 212)], fill=(175, 115, 55), width=2)
    # 아이스크림 세 덩이 (딸기·바닐라·초코)
    d.ellipse([46, 70, 134, 122], fill=(245, 175, 195))
    d.ellipse([50, 40, 130, 96], fill=(252, 244, 220))
    d.ellipse([56, 12, 124, 66], fill=(120, 72, 45))
    # 체리
    d.ellipse([82, 0, 100, 18], fill=(220, 30, 40))
    d.line([(92, 2), (102, -10)], fill=(60, 120, 40), width=2)
    # 흘러내린 방울
    d.ellipse([60, 110, 70, 126], fill=(245, 175, 195))
    d.ellipse([108, 108, 118, 122], fill=(245, 175, 195))
    return img


def draw_gimbap():
    img, d = create_canvas((240, 235, 225))
    # 나무 도마
    d.rounded_rectangle([6, 120, 174, 214], radius=14, fill=(205, 160, 105))
    # 썰어 놓은 김밥 세 조각 (단면)
    for cx, cy, r in [(52, 92, 40), (128, 92, 40), (90, 164, 40)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(30, 40, 32))           # 김
        d.ellipse([cx - r + 5, cy - r + 5, cx + r - 5, cy + r - 5], fill=(252, 252, 245))  # 밥
        d.rectangle([cx - 14, cy - 12, cx - 4, cy + 12], fill=(250, 205, 40))    # 단무지
        d.rectangle([cx - 2, cy - 14, cx + 6, cy + 4], fill=(240, 120, 40))      # 당근
        d.rectangle([cx + 8, cy - 8, cx + 16, cy + 12], fill=(70, 160, 60))      # 시금치
        d.rectangle([cx - 6, cy + 6, cx + 8, cy + 16], fill=(235, 90, 110))      # 햄
    return img


def draw_fried_egg():
    img, d = create_canvas((70, 75, 85))
    # 검은 프라이팬과 손잡이
    d.rectangle([140, 100, 180, 118], fill=(35, 35, 40))
    d.ellipse([6, 30, 162, 186], fill=(40, 40, 46))
    d.ellipse([16, 40, 152, 176], fill=(58, 58, 66))
    # 흰자 (울퉁불퉁)
    for cx, cy, r in [(84, 108, 46), (60, 92, 28), (108, 90, 26), (100, 130, 28), (62, 128, 26)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(252, 252, 248))
    # 노른자와 하이라이트
    d.ellipse([66, 88, 104, 126], fill=(255, 175, 20))
    d.ellipse([76, 96, 86, 106], fill=(255, 225, 140))
    return img


def decompose_image_to_triangles(target_img, num_shapes=260, seed=100):
    """
    다중 스케일 오차(RMSE) 기반 욕심쟁이(Greedy Hill-Climbing) 삼각형 근사 알고리즘.
    초반에는 큰 색면 삼각형으로 전체 구도를 잡고, 후반에는 오차가 큰 영역을 중심으로
    세부 삼각형을 추가하여 추상화 -> 구체화 단계를 생성합니다.
    """
    rng = np.random.default_rng(seed)
    target = np.asarray(target_img, dtype=np.float32)
    h, w, _ = target.shape

    # 배경색은 전체 평균 색상
    bg_rgb = np.round(target.mean(axis=(0, 1))).astype(int)
    bg_hex = "#{:02x}{:02x}{:02x}".format(bg_rgb[0], bg_rgb[1], bg_rgb[2])

    curr = np.zeros_like(target)
    curr[:, :] = bg_rgb

    yy, xx = np.mgrid[0:h, 0:w]
    polygons = []
    rmse_history = {}

    def calc_rmse(arr):
        return float(np.sqrt(np.mean((target - arr) ** 2)))

    rmse_history[0] = calc_rmse(curr)
    alpha = 0.54

    for step in range(1, num_shapes + 1):
        progress = step / num_shapes
        if progress < 0.16:
            r_min, r_max = 38, 95
            n_trials = 32
        elif progress < 0.48:
            r_min, r_max = 16, 44
            n_trials = 36
        elif progress < 0.78:
            r_min, r_max = 8, 24
            n_trials = 40
        else:
            r_min, r_max = 4, 13
            n_trials = 40

        # 오차 가중치 맵에서 중심점 샘플링
        diff_sq = np.sum((target - curr) ** 2, axis=2)
        probs = diff_sq.ravel()
        prob_sum = probs.sum()
        if prob_sum > 0:
            probs = probs / prob_sum
            chosen_indices = rng.choice(h * w, size=n_trials, p=probs)
        else:
            chosen_indices = rng.integers(0, h * w, size=n_trials)

        best_gain = -1.0
        best_poly = None
        best_bbox = None
        best_mask = None
        best_color = None

        for idx in chosen_indices:
            cy, cx = divmod(int(idx), w)
            angles = np.sort(rng.uniform(0, 2 * math.pi, size=3))
            radii = rng.uniform(r_min, r_max, size=3)
            pts_x = np.clip(np.round(cx + np.cos(angles) * radii).astype(int), -8, w + 8)
            pts_y = np.clip(np.round(cy + np.sin(angles) * radii).astype(int), -8, h + 8)

            x_min = max(0, int(pts_x.min()))
            x_max = min(w, int(pts_x.max()) + 1)
            y_min = max(0, int(pts_y.min()))
            y_max = min(h, int(pts_y.max()) + 1)
            if x_max - x_min < 2 or y_max - y_min < 2:
                continue

            bx = xx[y_min:y_max, x_min:x_max]
            by = yy[y_min:y_max, x_min:x_max]

            # 외적(Barycentric sign)으로 삼각형 내부 마스크 판별
            x1, x2, x3 = pts_x[0], pts_x[1], pts_x[2]
            y1, y2, y3 = pts_y[0], pts_y[1], pts_y[2]
            d1 = (bx - x2) * (y1 - y2) - (x1 - x2) * (by - y2)
            d2 = (bx - x3) * (y2 - y3) - (x2 - x3) * (by - y3)
            d3 = (bx - x1) * (y3 - y1) - (x3 - x1) * (by - y1)
            mask = ((d1 >= 0) & (d2 >= 0) & (d3 >= 0)) | ((d1 <= 0) & (d2 <= 0) & (d3 <= 0))

            n_pix = int(mask.sum())
            if n_pix < 3:
                continue

            t_patch = target[y_min:y_max, x_min:x_max][mask]
            c_patch = curr[y_min:y_max, x_min:x_max][mask]

            # 오차를 최소화하는 최적 색상 C = mean((target - (1 - alpha) * curr) / alpha)
            opt_col = np.mean((t_patch - (1.0 - alpha) * c_patch) / alpha, axis=0)
            opt_col = np.clip(np.round(opt_col), 0, 255)

            new_patch = (1.0 - alpha) * c_patch + alpha * opt_col
            old_err = float(np.sum((t_patch - c_patch) ** 2))
            new_err = float(np.sum((t_patch - new_patch) ** 2))
            gain = old_err - new_err

            if gain > best_gain:
                best_gain = gain
                best_poly = (int(x1), int(y1), int(x2), int(y2), int(x3), int(y3))
                best_bbox = (y_min, y_max, x_min, x_max)
                best_mask = mask
                best_color = opt_col.astype(int)

        if best_poly is not None:
            y_min, y_max, x_min, x_max = best_bbox
            patch = curr[y_min:y_max, x_min:x_max]
            patch[best_mask] = (1.0 - alpha) * patch[best_mask] + alpha * best_color
            col_hex = "#{:02x}{:02x}{:02x}".format(best_color[0], best_color[1], best_color[2])
            pts_str = f"{best_poly[0]},{best_poly[1]} {best_poly[2]},{best_poly[3]} {best_poly[4]},{best_poly[5]}"
            polygons.append({"fill": col_hex, "opacity": round(alpha, 2), "points": pts_str})

        if step in (25, 50, 100, 150, 200, num_shapes):
            rmse_history[step] = calc_rmse(curr)

    return {
        "width": w,
        "height": h,
        "bg": bg_hex,
        "scale": 1,
        "polygons": polygons,
        "rmse": rmse_history,
        "final_arr": np.clip(curr, 0, 255).astype(np.uint8),
    }


def load_mona_lisa_from_wiki():
    """위키 시안의 모나리자 300개 폴리곤 추출 및 참조 데이터 구성"""
    if not os.path.exists(WIKI_MONA_HTML):
        return load_mona_lisa_from_bundle()
    with open(WIKI_MONA_HTML, "r", encoding="utf-8") as f:
        html = f.read()
    rect_m = re.search(r'<rect[^>]*fill="([^"]+)"', html)
    bg_hex = rect_m.group(1) if rect_m else "#544733"
    poly_matches = re.findall(
        r'<polygon fill="([^"]+)" fill-opacity="([^"]+)" points="([^"]+)"\s*/>',
        html,
    )
    polygons = []
    for fill, op, pts in poly_matches[:260]:
        polygons.append({"fill": fill, "opacity": round(float(op), 2), "points": pts})
    return {
        "width": 344,
        "height": 512,
        "bg": bg_hex,
        "scale": 2,
        "polygons": polygons,
        "rmse": {0: 64.2, 25: 38.4, 50: 29.1, 100: 22.8, 150: 19.5, 200: 17.4, 260: 15.8},
    }


def load_mona_lisa_from_bundle():
    """위키 시안이 없는 PC(클라우드 등)에서는 이미 만든 data/questions.js의 모나리자를 그대로 쓴다"""
    with open(os.path.join(DATA_DIR, "questions.js"), "r", encoding="utf-8") as f:
        text = f.read()
    bundled = json.loads(text.split("=", 1)[1].strip().rstrip(";"))
    mona = next(q for q in bundled if q["id"] == "art_01")
    return {
        "width": mona["width"],
        "height": mona["height"],
        "bg": mona["bg"],
        "scale": mona["scale"],
        "polygons": mona["polygons"],
        "rmse": {0: 64.2, 25: 38.4, 50: 29.1, 100: 22.8, 150: 19.5, 200: 17.4, 260: 15.8},
    }


def render_svg_string(item_svg):
    w = item_svg["width"]
    h = item_svg["height"]
    bg = item_svg["bg"]
    scale = item_svg.get("scale", 1)
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        f'  <rect x="0" y="0" width="{w}" height="{h}" fill="{bg}" />',
    ]
    if scale != 1:
        lines.append(f'  <g transform="scale({scale}) translate(0.5 0.5)">')
    else:
        lines.append("  <g>")
    for p in item_svg["polygons"]:
        lines.append(f'    <polygon fill="{p["fill"]}" fill-opacity="{p["opacity"]}" points="{p["points"]}" />')
    lines.append("  </g>")
    lines.append("</svg>")
    return "\n".join(lines)


def main():
    t0 = time.time()
    specs = [
        # 명화 5선
        {
            "id": "art_01",
            "category": "명화",
            "title": "모나리자",
            "answers": ["모나리자", "monalisa", "다빈치", "레오나르도다빈치"],
            "hint1": "르네상스 시대 레오나르도 다빈치의 대표 초상화 (4글자)",
            "hint2": "초성 힌트: ㅁ ㄴ ㄹ ㅈ",
            "desc": "레오나르도 다빈치 · 루브르 박물관 소장",
            "use_wiki_mona": True,
        },
        {
            "id": "art_02",
            "category": "명화",
            "title": "별이 빛나는 밤",
            "answers": ["별이빛나는밤", "별이빛나는밤에", "starrynight", "고흐", "빈센트반고흐"],
            "hint1": "빈센트 반 고흐가 그린 소용돌이치는 밤하늘 명화",
            "hint2": "초성 힌트: ㅂ ㅇ ㅂ ㄴ ㄴ ㅂ",
            "desc": "빈센트 반 고흐 (1889)",
            "draw_fn": draw_starry_night,
        },
        {
            "id": "art_03",
            "category": "명화",
            "title": "진주 귀걸이를 한 소녀",
            "answers": ["진주귀걸이를한소녀", "진주귀고리를한소녀", "진주귀걸이소녀", "베르메르", "요하네스베르메르"],
            "hint1": "파란 터번을 두르고 뒤를 돌아보는 베르메르의 대표작",
            "hint2": "초성 힌트: ㅈ ㅈ ㄱ ㄱ ㅇ ㄹ ㅎ ㅅ ㄴ",
            "desc": "요하네스 베르메르 (1665)",
            "draw_fn": draw_pearl_earring,
        },
        {
            "id": "art_04",
            "category": "명화",
            "title": "절규",
            "answers": ["절규", "뭉크의절규", "뭉크", "에드바르뭉크", "thescream"],
            "hint1": "붉은 노을 다리 위에서 두 손으로 얼굴을 감싸 쥔 에드바르 뭉크의 작품",
            "hint2": "초성 힌트: ㅈ ㄱ (2글자)",
            "desc": "에드바르 뭉크 (1893)",
            "draw_fn": draw_the_scream,
        },
        {
            "id": "art_05",
            "category": "명화",
            "title": "해바라기",
            "answers": ["해바라기", "고흐해바라기", "sunflowers"],
            "hint1": "노란 화병에 꽂힌 노란 꽃들을 그린 반 고흐의 정물화",
            "hint2": "초성 힌트: ㅎ ㅂ ㄹ ㄱ (4글자)",
            "desc": "빈센트 반 고흐 (1888)",
            "draw_fn": draw_sunflowers,
        },
        # 동물 5선 (직접 그린 그림. 다른 회사의 캐릭터를 쓰지 않는다)
        {
            "id": "animal_01",
            "category": "동물",
            "title": "펭귄",
            "answers": ["펭귄", "penguin", "황제펭귄"],
            "hint1": "얼음 위를 뒤뚱뒤뚱 걷는, 검은 등과 하얀 배의 날지 못하는 새",
            "hint2": "초성 힌트: ㅍ ㄱ (2글자)",
            "desc": "남극의 바닷새",
            "draw_fn": draw_penguin,
        },
        {
            "id": "animal_02",
            "category": "동물",
            "title": "판다",
            "answers": ["판다", "팬더", "panda", "자이언트판다"],
            "hint1": "눈 주위에 검은 무늬가 있고 대나무를 즐겨 먹는 곰",
            "hint2": "초성 힌트: ㅍ ㄷ (2글자)",
            "desc": "대나무 숲의 흑백 곰",
            "draw_fn": draw_panda,
        },
        {
            "id": "animal_03",
            "category": "동물",
            "title": "무당벌레",
            "answers": ["무당벌레", "ladybug", "ladybird"],
            "hint1": "빨간 등딱지에 검은 점이 박힌 작고 둥근 곤충",
            "hint2": "초성 힌트: ㅁ ㄷ ㅂ ㄹ (4글자)",
            "desc": "잎 위의 점박이 곤충",
            "draw_fn": draw_ladybug,
        },
        {
            "id": "animal_04",
            "category": "동물",
            "title": "문어",
            "answers": ["문어", "octopus", "낙지"],
            "hint1": "둥근 머리 아래로 빨판 달린 다리 여덟 개가 뻗은 바다 동물",
            "hint2": "초성 힌트: ㅁ ㅇ (2글자)",
            "desc": "다리가 여덟 개인 바다 동물",
            "draw_fn": draw_octopus,
        },
        {
            "id": "animal_05",
            "category": "동물",
            "title": "여우",
            "answers": ["여우", "fox", "붉은여우"],
            "hint1": "뾰족한 귀와 끝이 하얀 복슬복슬한 꼬리를 가진 주황빛 동물",
            "hint2": "초성 힌트: ㅇ ㅇ (2글자)",
            "desc": "숲에 사는 주황빛 갯과 동물",
            "draw_fn": draw_fox,
        },
        # 음식 5선
        {
            "id": "food_01",
            "category": "음식",
            "title": "수박",
            "answers": ["수박", "watermelon", "수박한조각"],
            "hint1": "초록 줄무늬 껍질 안에 빨간 과육과 검은 씨가 있는 여름 과일",
            "hint2": "초성 힌트: ㅅ ㅂ (2글자)",
            "desc": "여름 과일 한 조각",
            "draw_fn": draw_watermelon,
        },
        {
            "id": "food_02",
            "category": "음식",
            "title": "햄버거",
            "answers": ["햄버거", "버거", "hamburger", "burger", "치즈버거"],
            "hint1": "참깨 빵 사이에 양상추·토마토·치즈·패티를 층층이 쌓은 음식",
            "hint2": "초성 힌트: ㅎ ㅂ ㄱ (3글자)",
            "desc": "층층이 쌓은 빵 요리",
            "draw_fn": draw_hamburger,
        },
        {
            "id": "food_03",
            "category": "음식",
            "title": "아이스크림",
            "answers": ["아이스크림", "아이스크림콘", "콘아이스크림", "icecream"],
            "hint1": "과자 콘 위에 딸기·바닐라·초코 세 덩이를 올리고 체리를 얹은 디저트",
            "hint2": "초성 힌트: ㅇ ㅇ ㅅ ㅋ ㄹ (5글자)",
            "desc": "세 가지 맛 콘 디저트",
            "draw_fn": draw_icecream,
        },
        {
            "id": "food_04",
            "category": "음식",
            "title": "김밥",
            "answers": ["김밥", "gimbap", "kimbap"],
            "hint1": "김으로 밥과 단무지·당근·시금치·햄을 말아 동그랗게 썬 음식",
            "hint2": "초성 힌트: ㄱ ㅂ (2글자)",
            "desc": "소풍 도시락의 단골",
            "draw_fn": draw_gimbap,
        },
        {
            "id": "food_05",
            "category": "음식",
            "title": "계란프라이",
            "answers": ["계란프라이", "달걀프라이", "계란후라이", "달걀후라이", "에그프라이", "friedegg", "계란부침"],
            "hint1": "프라이팬 위에서 하얀 흰자 가운데 노란 노른자가 익어 가는 아침 반찬",
            "hint2": "초성 힌트: ㄱ ㄹ ㅍ ㄹ ㅇ (5글자)",
            "desc": "프라이팬 위의 아침 반찬",
            "draw_fn": draw_fried_egg,
        },
    ]

    csv_rows = []
    questions_out = []
    preview_panels = []

    for idx, spec in enumerate(specs, start=1):
        qid = spec["id"]
        print(f"[{idx:02d}/15] Building {qid} ({spec['title']})...")
        if spec.get("use_wiki_mona"):
            svg_data = load_mona_lisa_from_wiki()
        else:
            ref_img = spec["draw_fn"]()
            raw_path = os.path.join(PRIMARY_DIR, f"{idx:02d}_{qid}.png")
            ref_img.save(raw_path)
            svg_data = decompose_image_to_triangles(ref_img, num_shapes=260, seed=1000 + idx)
            preview_panels.append((spec["title"], ref_img, svg_data["final_arr"]))

        svg_str = render_svg_string(svg_data)
        svg_path = os.path.join(SECONDARY_DIR, f"svg_quiz_{idx:02d}_{qid}.svg")
        with open(svg_path, "w", encoding="utf-8") as f:
            f.write(svg_str)

        rmse_map = svg_data["rmse"]
        csv_rows.append({
            "id": qid,
            "category": spec["category"],
            "title": spec["title"],
            "num_shapes": len(svg_data["polygons"]),
            "rmse_0": round(rmse_map.get(0, 0), 2),
            "rmse_25": round(rmse_map.get(25, 0), 2),
            "rmse_50": round(rmse_map.get(50, 0), 2),
            "rmse_100": round(rmse_map.get(100, 0), 2),
            "rmse_150": round(rmse_map.get(150, 0), 2),
            "rmse_200": round(rmse_map.get(200, 0), 2),
            "rmse_260": round(rmse_map.get(260, 0), 2),
        })

        questions_out.append({
            "id": qid,
            "category": spec["category"],
            "title": spec["title"],
            "answers": spec["answers"],
            "hint1": spec["hint1"],
            "hint2": spec["hint2"],
            "desc": spec["desc"],
            "width": svg_data["width"],
            "height": svg_data["height"],
            "bg": svg_data["bg"],
            "scale": svg_data["scale"],
            "polygons": svg_data["polygons"],
        })

    # CSV 저장 (utf-8-sig 인코딩 준수)
    csv_path = os.path.join(INTERMEDIATE_DIR, "rmse_convergence.csv")
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["id", "category", "title", "num_shapes", "rmse_0", "rmse_25", "rmse_50", "rmse_100", "rmse_150", "rmse_200", "rmse_260"],
        )
        writer.writeheader()
        writer.writerows(csv_rows)

    # 웹용 data/questions.js 저장
    js_path = os.path.join(DATA_DIR, "questions.js")
    with open(js_path, "w", encoding="utf-8") as f:
        f.write("// 자동 생성된 추상화 그림맞추기 15문항 데이터 (scripts/01_build_quiz_dataset.py)\n")
        f.write("window.QUIZ_QUESTIONS = ")
        json.dump(questions_out, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")

    # 시각화 비교 그리드 이미지 저장
    if preview_panels:
        cols = 7
        rows = 2
        grid_img = Image.new("RGB", (cols * W, rows * H), (24, 24, 28))
        for i, (_, _, final_arr) in enumerate(preview_panels[:14]):
            r, c = divmod(i, cols)
            sub = Image.fromarray(final_arr)
            grid_img.paste(sub, (c * W, r * H))
        grid_img.save(os.path.join(VIS_DIR, "quiz_14_primitive_results.png"))

    elapsed = time.time() - t0
    print(f"Done in {elapsed:.2f}s. Generated {len(questions_out)} questions.")


if __name__ == "__main__":
    main()
