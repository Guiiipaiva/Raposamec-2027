"""Detecção da linha preta e cálculo do erro para o controlador PID."""
"""Detecção da linha preta e cálculo do erro para o controlador PID."""
import cv2
import numpy as np

def detectar_linha(frame):
    #torna a imagem cinza
    imagemCinza = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)

    #torna o branco preto e o preto branco
    _, mascara = cv2.threshold(imagemCinza, 80, 255, cv2.THRESH_BINARY_INV)
    
    larguraImagem = mascara.shape[1]
    linha1 = mascara[220, :]
    linha2 = mascara[235, :]
    linha3 = mascara[250, :]
    linha4 = mascara[265, :]
    linha5 = mascara[280, :]
    
    countPreto1 = np.count_nonzero(linha1 == 255)
    countPreto2 = np.count_nonzero(linha2 == 255)
    countPreto3 = np.count_nonzero(linha3 == 255)
    countPreto4 = np.count_nonzero(linha4 == 255)
    countPreto5 = np.count_nonzero(linha5 == 255)

    #define a area que vai ser processada
    roiInferior = mascara[300:480, :]
    roiSuperior = mascara[200:300, :]

    # Acha os contornos das linhas inferiores
    contornosInferior, hierarquiaInferior = cv2.findContours(
        roiInferior,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    # Acha os contornos das linhas superiores
    contornosSuperior, hierarquiaSuperior = cv2.findContours(
        roiSuperior,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    quantidadeInferior = len(contornosInferior)
    quantidadeSuperior = len(contornosSuperior)

    #evita que essas variaveis nunca sejam criadas
    centroSuperior = None
    ySuperior = None
    momentosSUP = None
    retanguloSUP = None

    if contornosSuperior:
        maior_contornoSUP = max(contornosSuperior, key=cv2.contourArea)
        xSUP, ySUP, larguraSUP, alturaSUP = cv2.boundingRect(maior_contornoSUP)
        momentosSUP = cv2.moments(maior_contornoSUP)

        retanguloSUP = (xSUP, ySUP, larguraSUP, alturaSUP)

        if momentosSUP["m00"] > 0:
            centroSuperior = int(momentosSUP["m10"] / momentosSUP["m00"])
            ySuperior = int(momentosSUP["m01"] / momentosSUP["m00"])

    #acha o maior contorno e calcula o tamanho e posição do retangulo indicador

    yInferior = None
    centroInferior = None
    retanguloINF = None
    erroNormal = 0

    if contornosInferior:
        maior_contornoINF = max(contornosInferior, key=cv2.contourArea)
        xINF, yINF, larguraINF, alturaINF = cv2.boundingRect(maior_contornoINF)
        momentosINF = cv2.moments(maior_contornoINF)

        retanguloINF =(xINF, yINF, larguraINF, alturaINF)
    #se houver branco na imagem ela calcula a linha cinza
        if momentosINF["m00"] > 0:
            centroInferior = int(momentosINF["m10"] / momentosINF["m00"])
            yInferior = int(momentosINF["m01"] / momentosINF["m00"])
            
            #calcula o erro de acordo com a distancia da linha do centro
            erro =  centroInferior - 320
            erroNormal = erro / (frame.shape[1] / 2)

    angulo = None
    deltax = None
    if centroInferior is not None and centroSuperior is not None:
        deltax = centroSuperior - centroInferior

        if ySuperior is not None and yInferior is not None:
            deltay = (yInferior + 300) - (ySuperior +200)
            if deltay != 0:
                angulo = np.degrees(np.arctan(deltax / deltay))


    return centroInferior, centroSuperior, ySuperior, yInferior, erroNormal, deltax, mascara, retanguloINF, retanguloSUP, angulo, quantidadeInferior, quantidadeSuperior, contornosInferior, contornosSuperior, countPreto1, countPreto2, countPreto3, countPreto4, countPreto5

def analisar_segmentos(mascara, y):
    linha = mascara[y, :]

    segmentos = []
    inicio = None

    for x in range(len(linha)):

        if linha[x] > 0 and inicio is None:
            inicio = x

        elif linha[x] == 0 and inicio is not None:
            fim = x - 1
            largura = fim - inicio + 1

            segmentos.append((inicio, fim, largura))
            inicio = None

    if inicio is not None:
        fim = len(linha) - 1
        largura = fim - inicio + 1
        segmentos.append((inicio, fim, largura))

    return segmentos

def detectar_interseccao(leituras, larguraMinima=100, leiturasMinimas=2):

    leiturasLargas = 0

    for y, segmentos in leituras:

        maiorLargura = 0

        for inicio, fim, largura in segmentos:
            maiorLargura = max(maiorLargura, largura)

        if maiorLargura >= larguraMinima:
            leiturasLargas += 1

    return leiturasLargas >= leiturasMinimas