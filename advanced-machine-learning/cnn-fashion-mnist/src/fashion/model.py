# simple cnn for fashion-mnist classification
# two conv blocks plus some dense layers, nothing fancy
# designed to be small and fast for cpu inference

import torch
import torch.nn as nn


class FashionCNN(nn.Module):
    # lightweight cnn that takes 28x28 grayscale images and outputs 10 class logits
    
    def __init__(self, num_classes: int = 10, dropout: float = 0.5):
        super().__init__()
        
        # first conv block: 1 channel -> 32 channels
        # goes from (1,28,28) to (32,14,14)
        self.conv1 = nn.Conv2d(
            in_channels=1,
            out_channels=32,
            kernel_size=3,
            padding=1
        )
        self.relu1 = nn.ReLU()
        self.pool1 = nn.MaxPool2d(kernel_size=2, stride=2)
        
        # second conv block: 32 -> 64 channels
        # goes from (32,14,14) to (64,7,7)
        self.conv2 = nn.Conv2d(
            in_channels=32,
            out_channels=64,
            kernel_size=3,
            padding=1
        )
        self.relu2 = nn.ReLU()
        self.pool2 = nn.MaxPool2d(kernel_size=2, stride=2) # goes from (32,14,14) to (64,7,7)
        
        # dense layers for classification
        self.flatten = nn.Flatten()
        self.dropout = nn.Dropout(p=dropout)
        self.fc1 = nn.Linear(64 * 7 * 7, 128)
        self.relu3 = nn.ReLU()
        self.fc2 = nn.Linear(128, num_classes)
        
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # just push the input through all the layers
        # returns raw logits, not probabilities
        
        # conv blocks
        x = self.pool1(self.relu1(self.conv1(x)))
        x = self.pool2(self.relu2(self.conv2(x)))
        
        # flatten and classify
        x = self.flatten(x)
        x = self.dropout(x)
        x = self.relu3(self.fc1(x))
        x = self.fc2(x)
        
        return x
