# training script for the fashion-mnist classifier
# loads data, trains for a few epochs, saves the best model

import argparse
import json
from pathlib import Path
import random

import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, random_split
from torchvision import datasets

from fashion.labels import NUM_CLASSES
from fashion.model import FashionCNN
from fashion.preprocess import get_train_transform, get_test_transform

# where to save stuff
ROOT_DIR = Path(__file__).parent.parent.parent
ARTIFACTS_DIR = ROOT_DIR / "artifacts"
CHECKPOINT_DIR = ARTIFACTS_DIR / "checkpoints"
METRICS_FILE = ARTIFACTS_DIR / "metrics.json"

# training settings
EPOCHS = 10
BATCH_SIZE = 64
LEARNING_RATE = 0.001
VAL_SPLIT = 0.1
SEED = 42


def set_seed(seed: int):
    # set all random seeds so results are reproducible
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed(seed)


def load_data():
    # load fashion-mnist and split into train/val/test
    
    # download the training set
    train_val_dataset = datasets.FashionMNIST(
        root=str(ARTIFACTS_DIR / "data"),
        train=True,
        download=True,
        transform=get_train_transform()
    )
    
    # split into training and validation
    num_train = len(train_val_dataset)
    num_val = int(num_train * VAL_SPLIT)
    num_train = num_train - num_val
    
    train_dataset, val_dataset = random_split(
        train_val_dataset,
        [num_train, num_val],
        generator=torch.Generator().manual_seed(SEED)
    )
    
    # load test set
    test_dataset = datasets.FashionMNIST(
        root=str(ARTIFACTS_DIR / "data"),
        train=False,
        download=True,
        transform=get_test_transform()
    )
    
    # create data loaders
    train_loader = DataLoader(
        train_dataset,
        batch_size=BATCH_SIZE,
        shuffle=True,
        num_workers=0
    )
    
    val_loader = DataLoader(
        val_dataset,
        batch_size=BATCH_SIZE,
        shuffle=False,
        num_workers=0
    )
    
    test_loader = DataLoader(
        test_dataset,
        batch_size=BATCH_SIZE,
        shuffle=False,
        num_workers=0
    )
    
    return train_loader, val_loader, test_loader


def train_epoch(model, loader, criterion, optimizer, device):
    # train for one epoch
    model.train()
    
    running_loss = 0.0
    correct = 0
    total = 0
    
    for inputs, targets in loader:
        inputs, targets = inputs.to(device), targets.to(device)
        
        # forward pass
        optimizer.zero_grad()
        outputs = model(inputs)
        loss = criterion(outputs, targets)
        
        # backward pass
        loss.backward()
        optimizer.step()
        
        # track metrics
        running_loss += loss.item() * inputs.size(0)
        _, predicted = outputs.max(1)
        total += targets.size(0)
        correct += predicted.eq(targets).sum().item()
    
    epoch_loss = running_loss / total
    epoch_acc = correct / total
    
    return epoch_loss, epoch_acc


def evaluate(model, loader, criterion, device):
    # evaluate on validation or test set
    model.eval()
    
    running_loss = 0.0
    correct = 0
    total = 0
    
    with torch.no_grad():
        for inputs, targets in loader:
            inputs, targets = inputs.to(device), targets.to(device)
            
            outputs = model(inputs)
            loss = criterion(outputs, targets)
            
            running_loss += loss.item() * inputs.size(0)
            _, predicted = outputs.max(1)
            total += targets.size(0)
            correct += predicted.eq(targets).sum().item()
    
    epoch_loss = running_loss / total
    epoch_acc = correct / total
    
    return epoch_loss, epoch_acc


def main(epochs=EPOCHS):
    # main training loop
    set_seed(SEED)
    
    # setup
    device = torch.device("cpu")
    CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
    
    print(f"Device: {device}")
    print(f"Loading Fashion-MNIST dataset...")
    
    # load data
    train_loader, val_loader, test_loader = load_data()
    print(f"Train samples: {len(train_loader.dataset)}")
    print(f"Val samples: {len(val_loader.dataset)}")
    print(f"Test samples: {len(test_loader.dataset)}")
    
    # create model
    model = FashionCNN(num_classes=NUM_CLASSES).to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=LEARNING_RATE)
    
    print(f"\nModel parameters: {sum(p.numel() for p in model.parameters()):,}")
    
    # training loop
    best_val_acc = 0.0
    metrics = {
        "epochs": [],
        "train_loss": [],
        "train_acc": [],
        "val_loss": [],
        "val_acc": [],
    }
    
    print(f"\nTraining for {epochs} epochs...")
    print("-" * 70)
    
    for epoch in range(1, epochs + 1):
        # train
        train_loss, train_acc = train_epoch(
            model, train_loader, criterion, optimizer, device
        )
        
        # validate
        val_loss, val_acc = evaluate(model, val_loader, criterion, device)
        
        # track metrics
        metrics["epochs"].append(epoch)
        metrics["train_loss"].append(train_loss)
        metrics["train_acc"].append(train_acc)
        metrics["val_loss"].append(val_loss)
        metrics["val_acc"].append(val_acc)
        
        # save best checkpoint
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            checkpoint_path = CHECKPOINT_DIR / "best.pt"
            torch.save({
                "epoch": epoch,
                "model_state_dict": model.state_dict(),
                "optimizer_state_dict": optimizer.state_dict(),
                "val_acc": val_acc,
            }, checkpoint_path)
            print(f"Epoch {epoch:2d}: "
                  f"train_loss={train_loss:.4f}, train_acc={train_acc:.4f} | "
                  f"val_loss={val_loss:.4f}, val_acc={val_acc:.4f} ✓ [saved]")
        else:
            print(f"Epoch {epoch:2d}: "
                  f"train_loss={train_loss:.4f}, train_acc={train_acc:.4f} | "
                  f"val_loss={val_loss:.4f}, val_acc={val_acc:.4f}")
    
    print("-" * 70)
    
    # final test evaluation
    print(f"\nLoading best checkpoint (val_acc={best_val_acc:.4f})...")
    checkpoint = torch.load(CHECKPOINT_DIR / "best.pt")
    model.load_state_dict(checkpoint["model_state_dict"])
    
    test_loss, test_acc = evaluate(model, test_loader, criterion, device)
    print(f"Test accuracy: {test_acc:.4f}")
    
    # save metrics
    metrics["best_val_acc"] = best_val_acc
    metrics["test_acc"] = test_acc
    
    with open(METRICS_FILE, "w") as f:
        json.dump(metrics, f, indent=2)
    
    print(f"\nMetrics saved to {METRICS_FILE}")
    print(f"Best checkpoint saved to {CHECKPOINT_DIR / 'best.pt'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train Fashion-MNIST classifier")
    parser.add_argument(
        "--epochs",
        type=int,
        default=EPOCHS,
        help=f"Number of training epochs (default: {EPOCHS})"
    )
    args = parser.parse_args()
    
    main(epochs=args.epochs)
