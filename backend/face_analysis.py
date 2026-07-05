import cv2
import mediapipe as mp
import numpy as np
from PIL import Image

mp_face = mp.solutions.face_detection
mp_draw = mp.solutions.drawing_utils


class FaceAnalyzer:

    def __init__(self):
        self.detector = mp_face.FaceDetection(
            model_selection=1,
            min_detection_confidence=0.5
        )

    def load_image(self, uploaded_file):
        """
        Convert Streamlit uploaded image into OpenCV format
        """

        image = Image.open(uploaded_file).convert("RGB")
        image = np.array(image)

        return image

    def detect_face(self, image):
        """
        Detect face using MediaPipe
        """

        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        results = self.detector.process(rgb)

        if not results.detections:
            return None

        detection = results.detections[0]

        bbox = detection.location_data.relative_bounding_box

        h, w, _ = image.shape

        x = int(bbox.xmin * w)
        y = int(bbox.ymin * h)

        width = int(bbox.width * w)
        height = int(bbox.height * h)

        face = image[
            max(y,0):min(y+height,h),
            max(x,0):min(x+width,w)
        ]

        return face

    def analyze_skin(self, face):

        rgb = cv2.cvtColor(face, cv2.COLOR_BGR2RGB)

        avg = np.mean(rgb.reshape(-1,3), axis=0)

        r = avg[0]
        g = avg[1]
        b = avg[2]

        redness = float(r/(g+b+1))

        if redness > 0.60:
            circulation = "Good"
            score = 90

        elif redness > 0.45:
            circulation = "Moderate"
            score = 70

        else:
            circulation = "Low"
            score = 45

        return {

            "red": round(r,2),
            "green": round(g,2),
            "blue": round(b,2),

            "circulation": circulation,

            "score": score
        }

    def analyze(self, uploaded_file):

        image = self.load_image(uploaded_file)

        face = self.detect_face(image)

        if face is None:

            return {

                "success":False,

                "message":"No face detected."

            }

        result = self.analyze_skin(face)

        result["success"]=True

        result["face"]=face

        return result