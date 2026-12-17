"""Detecção de cores e marcadores (por exemplo, verde)."""
import cv2
import numpy as np

def detectar_verde(frame):
    imagemHSV = cv2.cvtColor(frame, cv2.COLOR_RGB2HSV)

    verdeMinimo = np.array([35, 50, 50])
    verdeMaximo = np.array([90, 255, 255])

    mascaraVerde = cv2.inRange(
        imagemHSV,
        verdeMinimo,
        verdeMaximo
    )

    return mascaraVerde