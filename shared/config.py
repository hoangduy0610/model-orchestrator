"""
Shared configuration
"""
import os

# Allowed model types
ALLOWED_MODELS = [
    'resnet18',
    'mobilenet_v2',
    'squeezenet',
    'shufflenet',
    'efficientnet_b0'
]

# Allowed image extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp', 'gif', 'webp'}

# Maximum file size (10MB)
MAX_FILE_SIZE = 10 * 1024 * 1024

# Queue configuration
QUEUE_NAME = os.getenv('QUEUE_NAME', 'image_processing_queue')
MAX_RETRIES = int(os.getenv('MAX_RETRIES', 3))

# Upload directory
UPLOAD_DIR = os.getenv('UPLOAD_DIR', '/app/uploads')

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
