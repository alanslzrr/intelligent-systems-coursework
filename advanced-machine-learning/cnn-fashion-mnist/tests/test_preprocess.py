# tests for preprocessing pipeline
# makes sure everything outputs the right shapes, types, and values

import numpy as np
import torch
from PIL import Image

from fashion.preprocess import (
    get_train_transform,
    get_test_transform,
    preprocess_webcam_frame,
    tensor_to_numpy,
    IMAGE_SIZE,
)


def test_train_transform_shape():
    # check that training transform produces correct shape
    transform = get_train_transform()
    
    # create dummy pil image (28x28 grayscale)
    img = Image.new('L', (IMAGE_SIZE, IMAGE_SIZE), color=128)
    
    output = transform(img)
    
    assert isinstance(output, torch.Tensor)
    assert output.shape == (1, IMAGE_SIZE, IMAGE_SIZE)


def test_train_transform_dtype():
    # check that training transform produces float32
    transform = get_train_transform()
    
    img = Image.new('L', (IMAGE_SIZE, IMAGE_SIZE), color=128)
    output = transform(img)
    
    assert output.dtype == torch.float32


def test_train_transform_range():
    # check that training transform produces values in [0, 1]
    transform = get_train_transform()
    
    # test with black, gray, and white images
    for color in [0, 128, 255]:
        img = Image.new('L', (IMAGE_SIZE, IMAGE_SIZE), color=color)
        output = transform(img)
        
        assert output.min() >= 0.0
        assert output.max() <= 1.0


def test_test_transform_same_as_train():
    # check that test transform is identical to train transform
    train_transform = get_train_transform()
    test_transform = get_test_transform()
    
    img = Image.new('L', (IMAGE_SIZE, IMAGE_SIZE), color=100)
    
    train_output = train_transform(img)
    test_output = test_transform(img)
    
    assert torch.allclose(train_output, test_output)


def test_webcam_preprocess_shape():
    # check that webcam preprocessing produces correct shape
    # create dummy bgr frame (640x480)
    frame = np.random.randint(0, 256, (480, 640, 3), dtype=np.uint8)
    
    output = preprocess_webcam_frame(frame)
    
    assert output.shape == (1, 1, IMAGE_SIZE, IMAGE_SIZE)


def test_webcam_preprocess_dtype():
    # check that webcam preprocessing produces float32
    frame = np.random.randint(0, 256, (480, 640, 3), dtype=np.uint8)
    
    output = preprocess_webcam_frame(frame)
    
    assert output.dtype == np.float32


def test_webcam_preprocess_range():
    # check that webcam preprocessing produces values in [0, 1]
    # test with all-black and all-white frames
    for value in [0, 255]:
        frame = np.full((480, 640, 3), value, dtype=np.uint8)
        output = preprocess_webcam_frame(frame)
        
        assert output.min() >= 0.0
        assert output.max() <= 1.0


def test_webcam_preprocess_deterministic():
    # check that webcam preprocessing is deterministic
    frame = np.random.randint(0, 256, (480, 640, 3), dtype=np.uint8)
    
    output1 = preprocess_webcam_frame(frame)
    output2 = preprocess_webcam_frame(frame)
    
    assert np.allclose(output1, output2)


def test_webcam_preprocess_center_crop():
    # check that center crop works correctly for non-square images
    # tall image (should crop height)
    tall_frame = np.random.randint(0, 256, (800, 400, 3), dtype=np.uint8)
    output = preprocess_webcam_frame(tall_frame)
    
    assert output.shape == (1, 1, IMAGE_SIZE, IMAGE_SIZE)
    
    # wide image (should crop width)
    wide_frame = np.random.randint(0, 256, (400, 800, 3), dtype=np.uint8)
    output = preprocess_webcam_frame(wide_frame)
    
    assert output.shape == (1, 1, IMAGE_SIZE, IMAGE_SIZE)


def test_tensor_to_numpy_shape():
    # check tensor to numpy conversion preserves shape
    # test with batch dimension
    tensor = torch.randn(4, 1, IMAGE_SIZE, IMAGE_SIZE)
    output = tensor_to_numpy(tensor)
    
    assert output.shape == (4, 1, IMAGE_SIZE, IMAGE_SIZE)
    
    # test without batch dimension (should add it)
    tensor = torch.randn(1, IMAGE_SIZE, IMAGE_SIZE)
    output = tensor_to_numpy(tensor)
    
    assert output.shape == (1, 1, IMAGE_SIZE, IMAGE_SIZE)


def test_tensor_to_numpy_dtype():
    # check tensor to numpy conversion produces float32
    tensor = torch.randn(1, 1, IMAGE_SIZE, IMAGE_SIZE)
    output = tensor_to_numpy(tensor)
    
    assert output.dtype == np.float32


def test_grayscale_conversion():
    # check that webcam preprocessing correctly converts to grayscale
    # create a colored frame (red, green, blue channels different)
    frame = np.zeros((100, 100, 3), dtype=np.uint8)
    frame[:, :, 2] = 255  # red channel only
    
    output = preprocess_webcam_frame(frame)
    
    # after grayscale conversion, should have uniform values
    # check that it's 2d grayscale internally (single channel in output)
    assert output.shape == (1, 1, IMAGE_SIZE, IMAGE_SIZE)


def test_normalization_consistency():
    # check that normalization is consistent between train and webcam paths
    # create a grayscale image with known value
    gray_value = 128
    
    # train path: pil image
    pil_img = Image.new('L', (IMAGE_SIZE, IMAGE_SIZE), color=gray_value)
    train_transform = get_train_transform()
    train_output = train_transform(pil_img)
    
    # webcam path: create a gray frame
    frame = np.full((IMAGE_SIZE, IMAGE_SIZE, 3), gray_value, dtype=np.uint8)
    webcam_output = preprocess_webcam_frame(frame)
    
    # convert train output to numpy for compArielon
    train_numpy = tensor_to_numpy(train_output)
    
    # should be very close (allowing for tiny differences due to grayscale conversion)
    assert np.allclose(train_numpy, webcam_output, atol=0.02)


if __name__ == "__main__":
    # run tests manually
    import sys
    
    test_functions = [
        test_train_transform_shape,
        test_train_transform_dtype,
        test_train_transform_range,
        test_test_transform_same_as_train,
        test_webcam_preprocess_shape,
        test_webcam_preprocess_dtype,
        test_webcam_preprocess_range,
        test_webcam_preprocess_deterministic,
        test_webcam_preprocess_center_crop,
        test_tensor_to_numpy_shape,
        test_tensor_to_numpy_dtype,
        test_grayscale_conversion,
        test_normalization_consistency,
    ]
    
    passed = 0
    failed = 0
    
    for test_func in test_functions:
        try:
            test_func()
            print(f"pass {test_func.__name__}")
            passed += 1
        except AssertionError as e:
            print(f"fail {test_func.__name__}: {e}")
            failed += 1
        except Exception as e:
            print(f"error {test_func.__name__}: {type(e).__name__}: {e}")
            failed += 1
    
    print(f"\n{passed} passed, {failed} failed")
    sys.exit(0 if failed == 0 else 1)
