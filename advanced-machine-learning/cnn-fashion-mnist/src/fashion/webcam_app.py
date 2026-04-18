# real-time webcam app for classifying fashion items
# shows predictions with confidence scores

import argparse
import time
from pathlib import Path

import cv2
import numpy as np

from fashion.infer_onnx import ONNXPredictor
from fashion.labels import CLASS_NAMES
from fashion.preprocess import preprocess_webcam_frame

# default model location
ROOT_DIR = Path(__file__).parent.parent.parent
DEFAULT_MODEL_PATH = ROOT_DIR / "artifacts" / "model.onnx"


class WebcamApp:
    # webcam app for real-time fashion-mnist classification
    # controls: 'q' to quit, spacebar to freeze/unfreeze
    
    def __init__(self, model_path: str | Path):
        # load the model and set up the app
        
        self.predictor = ONNXPredictor(model_path)
        self.frozen = False
        self.frozen_frame = None
        self.frozen_pred = None
        self.frozen_conf = None
        
        print("onnx model loaded")
        print("\ncontrols:")
        print("  'q' - quit")
        print("  'space' - freeze/unfreeze frame")
        
    def draw_overlay(self, frame: np.ndarray, pred_class: int, confidence: float, fps: float):
        # draw prediction info on the frame
        
        h, w = frame.shape[:2]
        
        # create semi-transparent overlay
        overlay = frame.copy()
        
        # draw top bar (dark background)
        cv2.rectangle(overlay, (0, 0), (w, 80), (0, 0, 0), -1)
        
        # blend overlay with original frame
        alpha = 0.7
        frame[:80] = cv2.addWeighted(overlay[:80], alpha, frame[:80], 1 - alpha, 0)
        
        # draw prediction text
        label_text = CLASS_NAMES[pred_class]
        conf_text = f"{confidence * 100:.1f}%"
        
        # main prediction
        cv2.putText(
            frame,
            label_text,
            (10, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.0,
            (0, 255, 0),
            2,
            cv2.LINE_AA
        )
        
        # confidence
        cv2.putText(
            frame,
            conf_text,
            (10, 65),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2,
            cv2.LINE_AA
        )
        
        # fps counter (top right)
        fps_text = f"FPS: {fps:.1f}"
        text_size = cv2.getTextSize(fps_text, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)[0]
        cv2.putText(
            frame,
            fps_text,
            (w - text_size[0] - 10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2,
            cv2.LINE_AA
        )
        
        # freeze indicator
        if self.frozen:
            cv2.putText(
                frame,
                "[FROZEN]",
                (w - 120, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 255),
                2,
                cv2.LINE_AA
            )
        
        # draw center crop indicator (helps with framing)
        min_dim = min(h, w)
        top = (h - min_dim) // 2
        left = (w - min_dim) // 2
        cv2.rectangle(
            frame,
            (left, top),
            (left + min_dim, top + min_dim),
            (0, 255, 255),
            2
        )
        
    def run(self):
        # run the webcam application
        
        # open camera
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            raise RuntimeError("Failed to open camera")
        
        print("\ncamera opened")
        print("starting inference...\n")
        
        # fps tracking
        fps_start_time = time.time()
        fps_counter = 0
        current_fps = 0.0
        
        try:
            while True:
                # read frame
                ret, frame = cap.read()
                if not ret:
                    print("Failed to read frame")
                    break
                
                # handle freeze state
                if self.frozen:
                    # use frozen frame and predictions
                    display_frame = self.frozen_frame.copy()
                    pred_class = self.frozen_pred
                    confidence = self.frozen_conf
                else:
                    # process current frame
                    display_frame = frame.copy()
                    
                    # preprocess for onnx
                    input_data = preprocess_webcam_frame(frame)
                    
                    # run inference
                    pred_class, probabilities = self.predictor.predict(input_data)
                    confidence = probabilities[pred_class]
                
                # update fps
                fps_counter += 1
                if time.time() - fps_start_time >= 1.0:
                    current_fps = fps_counter / (time.time() - fps_start_time)
                    fps_counter = 0
                    fps_start_time = time.time()
                
                # draw overlay
                self.draw_overlay(display_frame, pred_class, confidence, current_fps)
                
                # display
                cv2.imshow("Fashion-MNIST Classifier", display_frame)
                
                # handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                
                if key == ord('q'):
                    print("Quitting...")
                    break
                elif key == ord(' '):
                    # toggle freeze
                    if self.frozen:
                        self.frozen = False
                        print("Unfrozen")
                    else:
                        self.frozen = True
                        self.frozen_frame = frame.copy()
                        self.frozen_pred = pred_class
                        self.frozen_conf = confidence
                        print(f"Frozen: {CLASS_NAMES[pred_class]} ({confidence * 100:.1f}%)")
        
        finally:
            # cleanup
            cap.release()
            cv2.destroyAllWindows()
            print("camera closed")


def main():
    # entry point for the webcam app
    parser = argparse.ArgumentParser(
        description="real-time fashion-mnist classification with webcam"
    )
    parser.add_argument(
        "--model",
        type=str,
        default=str(DEFAULT_MODEL_PATH),
        help=f"path to onnx model (default: {DEFAULT_MODEL_PATH})"
    )
    
    args = parser.parse_args()
    
    # validate model path
    model_path = Path(args.model)
    if not model_path.exists():
        print(f"error: model not found at {model_path}")
        print("please export the model first:")
        print("  python -m fashion.export_onnx")
        return
    
    # run app
    app = WebcamApp(model_path)
    app.run()


if __name__ == "__main__":
    main()
