import time
import requests
from PIL import Image, ImageEnhance, ImageFilter
from io import BytesIO
from config import HF_API_KEY

MODELS = [
    "black-forest-labs/FLUX.1-schnell",
    "stabilityai/stable-diffusion-xl-base-1.0",
    "stable-diffusion-v1-5/stable-diffusion-v1-5",
    "CompVis/stable-diffusion-v1-4",
]

HEADERS = {"Authorization": f"Bearer {HF_API_KEY}", "Accept": "image/png"}

def generate_image_from_text(prompt):
    """prompt -> PIL.Image (or raises Exception)."""
    payload, last_err = {"inputs": prompt}, None

    for model in MODELS:
        url = f"https://router.huggingface.co/hf-inference/models/{model}"

        for _ in range(3):
            r = requests.post(url, headers=HEADERS, json=payload, timeout=120)
            ct = (r.headers.get("content-type") or "").lower()

            if r.status_code == 503 and "application/json" in ct:
                try:
                    wait_s = int(r.json().get("estimated_time", 5))
                except Exception:
                    wait_s = 5
                time.sleep(wait_s + 1)
                continue

            if r.status_code == 200 and "application/json" not in ct:
                try:
                    return Image.open(BytesIO(r.content)).convert("RGB")
                except Exception as e:
                    last_err = f"Request failed with status code 200: Could not decode image bytes: {e}"
                    break

            try:
                body = r.json() if "application/json" in ct else r.text
            except Exception:
                body = r.text
            last_err = f"Request failed with status code {r.status_code}: {body}"
            break

    raise Exception(last_err or "Request failed with status code 500: Unknown error")

def apply_daylight_effect(image):
    """Daylight Edition: brighter, slight contrast, blur radius 1."""
    img = ImageEnhance.Brightness(image).enhance(1.3)   # +30% brightness
    img = ImageEnhance.Contrast(img).enhance(1.1)       # +10% contrast
    return img.filter(ImageFilter.GaussianBlur(radius=1))

def apply_night_effect(image):
    """Night Mood Edition: darker, strong contrast, blur radius 0.5."""
    img = ImageEnhance.Brightness(image).enhance(0.9)   # -10% brightness
    img = ImageEnhance.Contrast(img).enhance(1.4)       # +40% contrast
    return img.filter(ImageFilter.GaussianBlur(radius=0.5))

def main():
    print("Welcome to the Image Magic Workshop!")
    print("This program generates an image from text and creates both Daylight and Night versions.")
    print("Type 'exit' to quit.\n")

    while True:
        user_input = input("Enter a description for the image (or 'exit' to quit):\n")
        if user_input.lower() == 'exit':
            print("Goodbye!")
            break

        try:
            print("\nGenerating image...")
            image = generate_image_from_text(user_input)

            print("Applying Daylight effect...")
            daylight_img = apply_daylight_effect(image)
            daylight_img.show()

            print("Applying Night Mood effect...")
            night_img = apply_night_effect(image)
            night_img.show()

            save_option = input("Do you want to save both versions? (yes/no): ").strip().lower()
            if save_option == 'yes':
                base_name = user_input.replace(" ", "_")
                daylight_img.save(f"{base_name}_daylight.png")
                night_img.save(f"{base_name}_night.png")
                print(f"Images saved as {base_name}_daylight.png and {base_name}_night.png\n")

            print("-" * 80 + "\n")
        except Exception as e:
            print(f"An error occurred: {e}\n")

if __name__ == "__main__":
    main()
