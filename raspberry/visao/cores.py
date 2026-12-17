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


def encontrar_regioes_verdes(mascaraVerde):
    altura, largura = mascaraVerde.shape

    yInicio = 350
    regiaoProx = mascaraVerde[yInicio:altura, :]

    quantidade, rotulos, estatisticas, centroides = (
        cv2.connectedComponentsWithStats(
            regiaoProx,
            connectivity=8
        )
    )

    regioes = []

    for i in range(1, quantidade):
        area = estatisticas[i, cv2.CC_STAT_AREA]

        if area > 50:
            centroX = int(centroides[i][0])
            centroY = int(centroides[i][1]) + yInicio

            regioes.append((centroX, centroY, area))

    return regioes

def identificar_lado_verde(regioesVerdes, mascaraLinha):
    resultados = []

    altura, largura = mascaraLinha.shape

    for centroX, centroY, area in regioesVerdes:

        # Analisa uma pequena faixa horizontal na altura do verde
        yInicio = max(0, centroY - 5)
        yFim = min(altura, centroY + 6)

        faixaLinha = mascaraLinha[yInicio:yFim, :]

        # Encontra os pixels brancos da máscara (linha preta original)
        pontosLinha = cv2.findNonZero(faixaLinha)

        if pontosLinha is None:
            resultados.append("indefinido")
            continue

        # Calcula o centro horizontal da linha
        centroLinha = int(np.mean(pontosLinha[:, 0, 0]))

        if centroX < centroLinha:
            resultados.append("esquerda")
        elif centroX > centroLinha:
            resultados.append("direita")
        else:
            resultados.append("indefinido")

    return resultados