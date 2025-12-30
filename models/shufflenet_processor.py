"""
ShuffleNet Model Processor
"""
import torch
import torchvision.models as models
from models.base_processor import BaseModelProcessor


class ShuffleNetProcessor(BaseModelProcessor):
    """ShuffleNet model processor"""
    
    def __init__(self):
        super().__init__('shufflenet')
    
    def load_model(self):
        """Load pretrained ShuffleNet model"""
        print(f"Loading {self.model_type} model...")
        self.model = models.shufflenet_v2_x0_5(pretrained=True)
        self.model.to(self.device)
        self.model.eval()
        print(f"{self.model_type} model loaded successfully on {self.device}")
