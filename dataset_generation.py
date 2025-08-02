import os
import shutil
import uuid
import itertools
import random
import string
import numpy as np
from captcha.image import ImageCaptcha
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import cv2

LETTERS = string.ascii_uppercase + string.digits


def apply_obfuscation(img):
    draw = ImageDraw.Draw(img)
    # Draw random lines
    for _ in range(random.randint(3, 6)):
        x1, y1 = random.randint(0, img.width), random.randint(0, img.height)
        x2, y2 = random.randint(0, img.width), random.randint(0, img.height)
        draw.line((x1, y1, x2, y2), fill=(0, 0, 0), width=1)
    return img


def apply_noise(img):
    cv_img = np.array(img)
    for _ in range(500):
        x = random.randint(0, img.width - 1)
        y = random.randint(0, img.height - 1)
        cv_img[y, x] = random.randint(0, 255)
    return Image.fromarray(cv_img)


def apply_colored(text, width, height):
    image = Image.new('RGB', (width, height), color=random.choice([(255,255,255), (230,230,250), (240,255,240)]))
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype("arial.ttf", 40)
    draw.text((10, 10), text, font=font, fill=random_color())
    return image


def random_color():
    return tuple(np.random.choice(range(50, 255), size=3))


def apply_connected_text(text, width, height):
    image = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype("arial.ttf", 42)
    x = 5
    for ch in text:
        draw.text((x, 5), ch, font=font, fill=random_color())
        x += 20  # Small gap to simulate connected chars
    return image


def apply_distortion(img):
    cv_img = np.array(img)
    h, w = cv_img.shape[:2]
    src = np.float32([[5, 5], [w - 5, 5], [5, h - 5], [w - 5, h - 5]])
    dst = np.float32([[random.randint(0, 10), random.randint(0, 10)],
                      [w - random.randint(0, 10), random.randint(0, 10)],
                      [random.randint(0, 10), h - random.randint(0, 10)],
                      [w - random.randint(0, 10), h - random.randint(0, 10)]])
    M = cv2.getPerspectiveTransform(src, dst)
    warped = cv2.warpPerspective(cv_img, M, (w, h))
    return Image.fromarray(warped)


def _gen_captcha(img_dir, num_of_letters, num_of_repetition, width, height, captcha_type):
    if os.path.exists(img_dir):
        shutil.rmtree(img_dir)
    os.makedirs(img_dir, exist_ok=True)

    base = ImageCaptcha(width=width, height=height)

    for counter in range(num_of_repetition):
        print(f"[{captcha_type}] generating {counter + 1}/{num_of_repetition}")
        for i in itertools.permutations([random.choice(LETTERS) for _ in range(10)], num_of_letters):
            text = ''.join(i)
            if captcha_type == "standard":
                img = base.generate_image(text)
            elif captcha_type == "obfuscated":
                img = base.generate_image(text)
                img = apply_obfuscation(img)
            elif captcha_type == "noisy":
                img = base.generate_image(text)
                img = apply_noise(img)
            elif captcha_type == "colored":
                img = apply_colored(text, width, height)
            elif captcha_type == "connected":
                img = apply_connected_text(text, width, height)
            elif captcha_type == "distorted":
                img = base.generate_image(text)
                img = apply_distortion(img)
            else:
                raise ValueError("Unknown CAPTCHA type")

            fname = os.path.join(img_dir, f"{text}_{uuid.uuid4()}.png")
            img.save(fname)


def gen_dataset(path, num_of_repetition, num_of_letters, width, height):
    types = ["standard", "obfuscated", "noisy", "colored", "connected", "distorted"]
    for captcha_type in types:
        _gen_captcha(os.path.join(path, captcha_type), num_of_letters, num_of_repetition, width, height, captcha_type)
    print("✅ All CAPTCHA types generated.")

gen_dataset("captcha_dataset", num_of_repetition=3, num_of_letters=5, width=160, height=60)
