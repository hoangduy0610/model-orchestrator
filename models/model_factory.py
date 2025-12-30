"""
Model factory to create appropriate processor based on model type
"""
from models.resnet18_processor import ResNet18Processor
from models.mobilenet_processor import MobileNetV2Processor
from models.squeezenet_processor import SqueezeNetProcessor
from models.shufflenet_processor import ShuffleNetProcessor
from models.efficientnet_processor import EfficientNetProcessor


class ModelFactory:
    """Factory class to create model processors"""
    
    @staticmethod
    def create_processor(model_type):
        """Create and return appropriate model processor"""
        processors = {
            'resnet18': ResNet18Processor,
            'mobilenet_v2': MobileNetV2Processor,
            'squeezenet': SqueezeNetProcessor,
            'shufflenet': ShuffleNetProcessor,
            'efficientnet_b0': EfficientNetProcessor
        }
        
        processor_class = processors.get(model_type)
        if not processor_class:
            raise ValueError(f"Unknown model type: {model_type}")
        
        return processor_class()
