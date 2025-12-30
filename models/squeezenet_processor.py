"""
SqueezeNet Model Processor
"""
import torch
import torchvision.models as models
from models.base_processor import BaseModelProcessor


class SqueezeNetProcessor(BaseModelProcessor):
    """SqueezeNet model processor"""
    
    def __init__(self):
        super().__init__('squeezenet')
    
    def load_model(self):
        """Load pretrained SqueezeNet model"""
        print(f"Loading {self.model_type} model...")
        self.model = models.squeezenet1_1(pretrained=True)
        self.model.to(self.device)
        self.model.eval()
        print(f"{self.model_type} model loaded successfully on {self.device}")
