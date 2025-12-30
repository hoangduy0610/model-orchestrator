"""
EfficientNet-B0 Model Processor
"""
import torch
import torchvision.models as models
from models.base_processor import BaseModelProcessor


class EfficientNetProcessor(BaseModelProcessor):
    """EfficientNet-B0 model processor"""
    
    def __init__(self):
        super().__init__('efficientnet_b0')
    
    def load_model(self):
        """Load pretrained EfficientNet-B0 model"""
        print(f"Loading {self.model_type} model...")
        self.model = models.efficientnet_b0(pretrained=True)
        self.model.to(self.device)
        self.model.eval()
        print(f"{self.model_type} model loaded successfully on {self.device}")
