# simple wrapper around onnx runtime for inference
# handles session management and probability computation

from pathlib import Path
from typing import Tuple

import numpy as np
import onnxruntime as ort


class ONNXPredictor:
    # wraps onnx runtime to make predictions easy
    
    def __init__(self, model_path: str | Path):
        # load the onnx model and create an inference session
        
        self.model_path = Path(model_path)
        
        if not self.model_path.exists():
            raise FileNotFoundError(f"ONNX model not found: {self.model_path}")
        
        # create inference session (cpu only)
        self.session = ort.InferenceSession(
            str(self.model_path),
            providers=["CPUExecutionProvider"]
        )
        
        # get input/output names
        self.input_name = self.session.get_inputs()[0].name
        self.output_name = self.session.get_outputs()[0].name
        
    def predict(self, input_data: np.ndarray) -> Tuple[int, np.ndarray]:
        # run inference on a single input
        # returns the predicted class and all probabilities
        
        # make sure dtype is correct
        if input_data.dtype != np.float32:
            input_data = input_data.astype(np.float32)
        
        # run inference (gets logits)
        logits = self.session.run(
            [self.output_name],
            {self.input_name: input_data}
        )[0]
        
        # apply softmax to get probabilities
        # using the stable version: softmax(x) = exp(x - max(x)) / sum(exp(x - max(x)))
        logits = logits[0]
        exp_logits = np.exp(logits - np.max(logits))
        probabilities = exp_logits / np.sum(exp_logits)
        
        # get predicted class
        predicted_class = int(np.argmax(probabilities))
        
        return predicted_class, probabilities
    
    def predict_batch(self, input_data: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        # run inference on multiple inputs at once
        # returns predicted classes and probabilities for each
        
        # make sure dtype is correct
        if input_data.dtype != np.float32:
            input_data = input_data.astype(np.float32)
        
        # run inference
        logits = self.session.run(
            [self.output_name],
            {self.input_name: input_data}
        )[0]
        
        # apply softmax to each sample
        exp_logits = np.exp(logits - np.max(logits, axis=1, keepdims=True))
        probabilities = exp_logits / np.sum(exp_logits, axis=1, keepdims=True)
        
        # get predicted classes
        predicted_classes = np.argmax(probabilities, axis=1)
        
        return predicted_classes, probabilities
