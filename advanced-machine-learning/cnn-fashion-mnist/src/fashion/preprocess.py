# preprocessing is super important here - training and webcam inference need to match exactly
# if these don't line up, the model will give garbage predictions and you won't even know why

import cv2
import numpy as np
import torch
from torchvision import transforms

# fashion-mnist images are always 28x28
IMAGE_SIZE = 28

# we just normalize pixels to 0-1 range, keeps it simple
PIXEL_MIN = 0.0
PIXEL_MAX = 1.0


def get_train_transform():
    # for training, just convert PIL images to tensors
    # ToTensor automatically scales from 0-255 to 0-1 which is what we want
    return transforms.Compose([
        transforms.ToTensor(),
    ])


def get_test_transform():
    # test preprocessing is the same as training for this project
    return get_train_transform()


def preprocess_webcam_frame(frame: np.ndarray) -> np.ndarray:
    # take a webcam frame and turn it into what the model expects
    # this has to match training exactly or predictions will be wrong
    
    h, w = frame.shape[:2]
    
    # crop to a square from the center
    min_dim = min(h, w)
    top = (h - min_dim) // 2
    left = (w - min_dim) // 2
    cropped = frame[top:top + min_dim, left:left + min_dim]
    
    # convert from color to grayscale
    gray = cv2.cvtColor(cropped, cv2.COLOR_BGR2GRAY)
    
    # resize down to 28x28
    resized = cv2.resize(gray, (IMAGE_SIZE, IMAGE_SIZE), interpolation=cv2.INTER_AREA)
    
    # normalize pixel values to 0-1 range
    normalized = resized.astype(np.float32) / 255.0
    
    # add batch and channel dimensions to match model input
    nchw = normalized[np.newaxis, np.newaxis, :, :]
    
    return nchw


def tensor_to_numpy(tensor: torch.Tensor) -> np.ndarray:
    # convert pytorch tensor to numpy for onnx
    arr = tensor.cpu().numpy().astype(np.float32)
    
    # make sure we have a batch dimension
    if arr.ndim == 3:
        arr = arr[np.newaxis, :]
    
    return arr
