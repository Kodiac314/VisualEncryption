'''
Visual Cryptography

click and drag to move encrypted parts
press SPACE to auto align the images
press `m` to toggle between union modes (avg, OR)
'''

import pygame
import numpy as np
from PIL import Image
import random

image_path = "image.jpg"

# Visual Cryptography (2,2)
def mask(val: int, threshold: int = 128):
    p1 = random.choice([
        [0, 255, 0, 255],
        [0, 255, 255, 0],
        [255, 0, 0, 255],
        [255, 0, 255, 0]
    ])
    p2 = [255 - x for x in p1]
    # 0 if val < 128 else 255
    return (p1, p2) if val > threshold else (p1, p1)

def visual_cryptography(image_path, threshold=128):
    img = Image.open(image_path).convert("RGB").resize((250, 250), Image.Resampling.LANCZOS)
    w, h = img.size
    pixels = img.load()

    share1 = Image.new("RGB", (w * 2, h * 2), 255)
    share2 = Image.new("RGB", (w * 2, h * 2), 255)

    s1 = share1.load()
    s2 = share2.load()

    for y in range(h):
        for x in range(w):
            r, g, b = pixels[x, y]
            
            r1, r2 = mask(r, threshold)
            g1, g2 = mask(g, threshold)
            b1, b2 = mask(b, threshold)
            
            p1 = list(zip(r1, g1, b1))
            p2 = list(zip(r2, g2, b2))
            
            s1[x*2, y*2], s1[x*2+1, y*2], s1[x*2, y*2+1], s1[x*2+1, y*2+1] = p1
            s2[x*2, y*2], s2[x*2+1, y*2], s2[x*2, y*2+1], s2[x*2+1, y*2+1] = p2
    
    return share1, share2

# Generate Shares
share_img1, share_img2 = visual_cryptography(image_path)

# Pygame Setup
pygame.init()
WIDTH, HEIGHT = 1000, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Visual Cryptography")

clock = pygame.time.Clock()

def pil_to_surface(pil_img):
    return pygame.image.fromstring(
        pil_img.tobytes(), pil_img.size, pil_img.mode
    )

surf1 = pil_to_surface(share_img1)
surf2 = pil_to_surface(share_img2)

rect1 = surf1.get_rect(topleft=(10, 10))
rect2 = surf2.get_rect(topleft=(500, 100))

dragging = None
offset = (0, 0)

# Handle Overlap
def blend_overlap(screen, surf1, rect1, surf2, rect2):
    overlap = rect1.clip(rect2)
    if overlap.width == 0 or overlap.height == 0:
        return

    arr1 = pygame.surfarray.array3d(surf1)
    arr2 = pygame.surfarray.array3d(surf2)

    x1, y1 = overlap.x - rect1.x, overlap.y - rect1.y
    x2, y2 = overlap.x - rect2.x, overlap.y - rect2.y

    r1 = arr1[x1:x1+overlap.width, y1:y1+overlap.height]
    r2 = arr2[x2:x2+overlap.width, y2:y2+overlap.height]

    if blend_combine: # blend add (OR)
        blended = ((r1.astype(np.uint16) | r2.astype(np.uint16))).astype(np.uint8)
    else: # blend average
        blended = ((r1.astype(np.uint16) + r2.astype(np.uint16)) // 2).astype(np.uint8)
    surf = pygame.surfarray.make_surface(blended)

    screen.blit(surf, overlap.topleft)

# Game Loop
align = False
blend_combine = True

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_SPACE:
                align = not align
            elif event.key == pygame.K_m:
                blend_combine = not blend_combine
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if rect1.collidepoint(event.pos):
                dragging = rect1
            elif rect2.collidepoint(event.pos):
                dragging = rect2
            if dragging:
                offset = (event.pos[0] - dragging.x, event.pos[1] - dragging.y)

        elif event.type == pygame.MOUSEBUTTONUP:
            dragging = None

        elif event.type == pygame.MOUSEMOTION and dragging:
            dragging.x = event.pos[0] - offset[0]
            dragging.y = event.pos[1] - offset[1]

    if align:
        rect1.x += 1 if rect1.x < rect2.x else -1 if rect1.x > rect2.x else 0
        rect1.y += 1 if rect1.y < rect2.y else -1 if rect1.y > rect2.y else 0
        rect2.x += -1 if rect1.x < rect2.x else 1 if rect1.x > rect2.x else 0
        rect2.y += -1 if rect1.y < rect2.y else 1 if rect1.y > rect2.y else 0
        align ^= (rect1.x == rect2.x and rect1.y == rect2.y)
    
    screen.fill((20, 20, 20))
    screen.blit(surf1, rect1)
    screen.blit(surf2, rect2)

    blend_overlap(screen, surf1, rect1, surf2, rect2)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
