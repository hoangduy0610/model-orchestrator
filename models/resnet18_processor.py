"""
ResNet18 Model Processor
"""
import torch
import torchvision.models as models
from models.base_processor import BaseModelProcessor


class ResNet18Processor(BaseModelProcessor):
    """ResNet18 model processor"""
    
    def __init__(self):
        super().__init__('resnet18')
    
    def load_model(self):
        """Load pretrained ResNet18 model"""
        print(f"Loading {self.model_type} model...")
        self.model = models.resnet18(pretrained=True)
        self.model.to(self.device)
        self.model.eval()
        print(f"{self.model_type} model loaded successfully on {self.device}")
