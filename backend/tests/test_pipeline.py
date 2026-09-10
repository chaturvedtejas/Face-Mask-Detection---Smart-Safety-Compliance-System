import pytest
import numpy as np
from backend.pipeline import CompliancePipeline

def test_pipeline_inference(sample_image, test_db):
    """Test the inference pipeline with a single mock image."""
    # Initialize pipeline (might take time due to model loading)
    pipeline = CompliancePipeline()
    
    # Process sample image
    processed_frame = pipeline.process_frame(sample_image)
    
    # Check if frame shape is maintained
    assert processed_frame.shape == sample_image.shape
    assert isinstance(processed_frame, np.ndarray)

def test_output_format():
    """Verify classes and colors are correctly defined."""
    pipeline = CompliancePipeline()
    assert len(pipeline.classes) == 3
    assert "Proper Mask" in pipeline.classes
    assert len(pipeline.colors) == 3
