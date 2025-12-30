"""
Base model processor interface
"""
from abc import ABC, abstractmethod
import torch
from PIL import Image
from torchvision import transforms


class BaseModelProcessor(ABC):
    """Abstract base class for model processors"""
    
    def __init__(self, model_type):
        self.model_type = model_type
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = None
        self.transform = None
        self._setup_transform()
    
    def _setup_transform(self):
        """Setup image transformation pipeline"""
        self.transform = transforms.Compose([
            transforms.Resize(256),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])
    
    @abstractmethod
    def load_model(self):
        """Load the specific model - to be implemented by subclasses"""
        pass
    
    def preprocess_image(self, image_path):
        """Preprocess image for model input"""
        image = Image.open(image_path).convert('RGB')
        image_tensor = self.transform(image)
        image_tensor = image_tensor.unsqueeze(0)  # Add batch dimension
        return image_tensor.to(self.device)
    
    def predict(self, image_path):
        """Run inference on image"""
        # Load model if not already loaded
        if self.model is None:
            self.load_model()
        
        # Preprocess image
        image_tensor = self.preprocess_image(image_path)
        
        # Run inference
        self.model.eval()
        with torch.no_grad():
            outputs = self.model(image_tensor)
            probabilities = torch.nn.functional.softmax(outputs, dim=1)
        
        # Get top 5 predictions
        top5_prob, top5_catid = torch.topk(probabilities, 5)
        
        predictions = []
        for i in range(top5_prob.size(1)):
            predictions.append({
                'class_id': int(top5_catid[0][i]),
                'confidence': float(top5_prob[0][i])
            })
        
        return {
            'model_type': self.model_type,
            'predictions': predictions,
            'device': str(self.device)
        }
