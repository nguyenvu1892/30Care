import cv2
import numpy as np
from io import BytesIO


# MediaPipe face mesh lip landmark indices
UPPER_LIP = [61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291]
LOWER_LIP = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291]
LEFT_CHEEK = [234, 93, 132, 58, 172, 136, 150, 149, 176, 148]
RIGHT_CHEEK = [454, 323, 361, 288, 397, 365, 379, 378, 400, 377]


class TryOnService:
    """Virtual makeup try-on using face landmarks and image blending."""

    def _detect_landmarks(self, image: np.ndarray) -> list[tuple]:
        """Detect 468 face mesh landmarks using MediaPipe."""
        import mediapipe as mp

        face_mesh = mp.solutions.face_mesh.FaceMesh(
            static_image_mode=True,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
        )
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(rgb)
        face_mesh.close()

        if not results.multi_face_landmarks:
            return []

        landmarks = results.multi_face_landmarks[0].landmark
        return [(lm.x, lm.y, lm.z) for lm in landmarks]

    async def apply_makeup(
        self,
        image_bytes: bytes,
        makeup_type: str = "lipstick",
        color: tuple = (180, 50, 50),
        intensity: float = 0.5,
    ) -> bytes:
        """Apply virtual makeup and return processed image bytes."""
        arr = np.frombuffer(image_bytes, dtype=np.uint8)
        image = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        if image is None:
            return image_bytes

        h, w = image.shape[:2]
        landmarks = self._detect_landmarks(image)
        if not landmarks:
            return image_bytes

        # Convert normalized landmarks to pixel coordinates
        points = [(int(lm[0] * w), int(lm[1] * h)) for lm in landmarks]

        # Create overlay
        overlay = image.copy()

        if makeup_type == "lipstick":
            self._apply_to_region(overlay, points, UPPER_LIP + LOWER_LIP, color)
        elif makeup_type == "blush":
            self._apply_to_region(overlay, points, LEFT_CHEEK, color)
            self._apply_to_region(overlay, points, RIGHT_CHEEK, color)

        # Alpha blend
        result = cv2.addWeighted(overlay, intensity, image, 1 - intensity, 0)

        _, buf = cv2.imencode(".jpg", result, [cv2.IMWRITE_JPEG_QUALITY, 90])
        return buf.tobytes()

    def _apply_to_region(
        self,
        image: np.ndarray,
        points: list[tuple],
        indices: list[int],
        color: tuple,
    ):
        """Fill a polygon region defined by landmark indices with a color."""
        region_pts = np.array(
            [points[i] for i in indices if i < len(points)], dtype=np.int32
        )
        if len(region_pts) >= 3:
            cv2.fillPoly(image, [region_pts], color)
