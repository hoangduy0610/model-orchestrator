"""
Simple test image generator for testing the API
"""
from PIL import Image, ImageDraw, ImageFont
import random

def create_test_image(filename='test_image.jpg', size=(224, 224)):
    """Create a simple test image"""
    # Create image with random color
    color = (
        random.randint(50, 200),
        random.randint(50, 200),
        random.randint(50, 200)
    )
    img = Image.new('RGB', size, color=color)
    
    # Draw some shapes
    draw = ImageDraw.Draw(img)
    
    # Draw circle
    draw.ellipse([50, 50, 174, 174], fill=(255, 255, 255), outline=(0, 0, 0), width=3)
    
    # Draw rectangle
    draw.rectangle([100, 100, 200, 150], fill=(255, 0, 0), outline=(0, 0, 0), width=2)
    
    # Add text
    try:
        draw.text((80, 180), "TEST", fill=(255, 255, 255))
    except:
        pass
    
    # Save
    img.save(filename)
    print(f"Test image created: {filename}")
    return filename

if __name__ == '__main__':
    create_test_image()
