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


def contar_verde(mascaraVerde):
    altura, largura = mascaraVerde.shape

    yInicio = 350
    regiaoProx = mascaraVerde[yInicio:altura, :]

    metade = largura // 2

    regiaoEsq = regiaoProx[:, :metade]
    regiaoDir = regiaoProx[:, metade:]

    pixelEsq = cv2.countNonZero(regiaoEsq)
    pixelDir = cv2.countNonZero(regiaoDir)

    return pixelEsq, pixelDir

def identificar_verde(mascaraVerde):
    pixelEsq, pixelDir = contar_verde(mascaraVerde)

    limite = 300

    esquerda = pixelEsq > limite
    direita = pixelDir > limite

    if esquerda and direita:
        return "os dois"

    elif esquerda:
        return "esquerda"

    elif direita:
        return "direita"

    else:
        return "nenhum"