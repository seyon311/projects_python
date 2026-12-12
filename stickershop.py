# ================================
# STICKER SHOP
# ================================

# ---------- SETUP (given to you) ----------
import cv2
import numpy as np

photo = np.full((256, 512, 3), (200, 210, 220), np.uint8)            # a light table
cv2.circle(photo, (256, 150), 80, (40, 40, 200), -1)                 # a red apple
cv2.ellipse(photo, (300, 58), (30, 14), -30, 0, 360, (60, 170, 60), -1)  # its green leaf
cv2.rectangle(photo, (420, 30), (500, 110), (150, 110, 70), -1)      # a blue mug behind it
clicks = [(256, 150, 1), (460, 60, 0)]                               # click: the apple. Right-click: the mug.

guesses = np.full((3, 256, 256), -4.0, np.float32)                   # SAM's 3 guesses (256 x 256), in no order
cv2.ellipse(guesses[0], (128, 150), (40, 80), 0, 0, 360, 4.0, -1)    # the apple without its leaf
cv2.ellipse(guesses[1], (128, 150), (10, 20), 0, 0, 360, 4.0, -1)    # only a shiny spot on the apple
cv2.ellipse(guesses[2], (128, 150), (40, 80), 0, 0, 360, 4.0, -1)    # the apple with its leaf
cv2.ellipse(guesses[2], (150, 58), (15, 14), -30, 0, 360, 4.0, -1)
print("Photo", photo.shape, "guesses", guesses.shape)

# ---------- PART 1: clicks to prompts ----------
print("\nPART 1: Prompts for SAM")
points = np.array([[x * 1024 / 512, y * 1024 / 256] for x, y, label in clicks], np.float32)  # scale to SAM's 1024 x 1024
labels = np.array([label for x, y, label in clicks], np.int64)
print("Points:", points.tolist(), "labels:", labels.tolist())
print("Shapes for SAM:", points[None, None].shape, labels[None, None].shape)

# ---------- PART 2: sort the guesses ----------
print("\nPART 2: Part, bigger, whole")
ordered = sorted(guesses, key=lambda m: (m > 0).sum())
print("Sizes:", [int((g > 0).sum()) for g in ordered])

# ---------- PART 3: the whole apple, photo-sized ----------
print("\nPART 3: Mask")
mask = (cv2.resize(ordered[2], (512, 256)) > 0).astype(np.uint8)
print("Mask", mask.shape, "covers", int(mask.sum()), "pixels")

# ---------- PART 4: the sticker ----------
print("\nPART 4: Sticker")
x, y, w, h = cv2.boundingRect(mask)
alpha = cv2.GaussianBlur(mask * 255, (3, 3), 0)
sticker = np.dstack([photo, alpha])[y:y + h, x:x + w]
print("Box:", (x, y, w, h), " sticker", sticker.shape)
print("Alpha in the middle:", sticker[h // 2, w // 2, 3], " in the top-left corner:", sticker[0, 0, 3])
cv2.imwrite("sticker.png", sticker)
