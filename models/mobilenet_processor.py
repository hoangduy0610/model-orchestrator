"""
MobileNetV2 Model Processor
"""
import torch
import torchvision.models as models
from models.base_processor import BaseModelProcessor


class MobileNetV2Processor(BaseModelProcessor):
    """MobileNetV2 model processor"""
    
    def __init__(self):
        super().__init__('mobilenet_v2')
    
    def load_model(self):
        """Load pretrained MobileNetV2 model"""
        print(f"Loading {self.model_type} model...")
        self.model = models.mobilenet_v2(pretrained=True)
        self.model.to(self.device)
        self.model.eval()
        print(f"{self.model_type} model loaded successfully on {self.device}")
