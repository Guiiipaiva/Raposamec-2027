import cv2
import numpy as np
from picamera2 import Picamera2
from flask import Flask, Response

app = Flask(__name__)

#cria e cofigura a camera
camera = Picamera2()
config = camera.create_video_configuration( main={"format": "RGB888", "size": (640, 480)})

camera.configure(config)
camera.start()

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

    #acha os contornos das linhas inferiores
    contornosInferior, hierarquiaInferior = cv2.findContours(
        roiInferior, 
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )
    #acha os contornos das linhas superiores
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
    erroNormal = None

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

def gerar_video():
    while True:

        #captura a imagem
        frame = camera.capture_array()
        visualizacao = frame.copy()

        centroInferior, centroSuperior, ySuperior, yInferior, erroNormal, deltax, mascara, retanguloINF, retanguloSUP, angulo, quantidadeInferior, quantidadeSuperior, contornosInferior, contornosSuperior, countPreto1, countPreto2, countPreto3, countPreto4, countPreto5 = detectar_linha(frame)

        possuiInterseccao = interseccao(countPreto1, countPreto2)

        cv2.putText(visualizacao, f"220: {countPreto1}", (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 2)
        cv2.putText(visualizacao, f"235: {countPreto2}", (10, 115), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 2)
        cv2.putText(visualizacao, f"250: {countPreto3}", (10, 140), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 2)
        cv2.putText(visualizacao, f"265: {countPreto4}", (10, 165), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 2)
        cv2.putText(visualizacao, f"280: {countPreto5}", (10, 190), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 2)

        for y in [220, 235, 250, 265, 280]:
            cv2.line(visualizacao, (0, y), (639, y), (0, 255, 255), 1)

        cv2.drawContours(visualizacao, contornosSuperior, -1, (255,0,0), 2, offset=(0,200))
        cv2.drawContours(visualizacao, contornosInferior, -1, (125,125,0), 2, offset=(0,300))
        #desenha o retangulo que mostra onde o rasp esta lendo
        cv2.rectangle(visualizacao, (0, 300), (639, 479), (255,0,0), 2)

        cv2.putText(visualizacao
                                , f"Interseccao: {possuiInterseccao}"
                                , (10, 220)
                                , cv2.FONT_HERSHEY_SIMPLEX
                                , 0.7
                                , (0,255,255)
                                , 2)
        
        if erroNormal is not None:
            cv2.putText(visualizacao
                        , f"erro: {erroNormal}"
                        , (10, 30)
                        , cv2.FONT_HERSHEY_SIMPLEX
                        , 0.7
                        , (255,255,255)
                        , 2)
        
        if angulo is not None:
            cv2.putText(visualizacao
                        , f"angulo: {angulo:.2f}"
                        , (10, 60)
                        , cv2.FONT_HERSHEY_SIMPLEX
                        , 0.7
                        , (255,255,255)
                        , 2)


        if retanguloINF is not None:
            #desempacota o retangulo
            x, y, largura, altura = retanguloINF

            #cria um retangulo de acordo com as cordenadas e proporções da linha
            cv2.rectangle(visualizacao, (x, y +300)
                          , (x + largura, y + 300 + altura)
                          , (0,255,0), 4)

        if yInferior is not None:
            cv2.circle(visualizacao, (centroInferior,yInferior + 300), 6, (0, 255, 0), -1)

        if centroSuperior is not None and centroInferior is not None and ySuperior is not None and yInferior is not None:
            cv2.line(visualizacao, (centroSuperior, ySuperior + 200), (centroInferior, yInferior + 300), (255,0,0), 4 )

        if retanguloSUP is not None:
            #desempacota o retangulo
            x, y, largura, altura = retanguloSUP

            #cria um retangulo de acordo com as cordenadas e proporções da linha
            cv2.rectangle(visualizacao
                          , (x, y +200)
                          , (x + largura, y + 200 + altura)
                          , (255,0,0), 4)

        #posiciona a linha central que segue a linha da pista 

        if ySuperior is not None:
            cv2.circle(visualizacao, (centroSuperior,ySuperior + 200), 6, (255, 0, 0), -1)

        sucesso, imagem = cv2.imencode(".jpg", visualizacao)

        if not sucesso:
            continue

        dados = imagem.tobytes()

        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n"
            + dados + b"\r\n"
        )

def interseccao(countPreto1, countPreto2): 
    if countPreto1 > 500 and countPreto2 > 500:
        interseccao = True
    else:
        interseccao = False

    return interseccao

@app.route("/")
def inicio():
    return """
    <html>
    <head><title>Detector de Linha</title></head>
    <body style="background:#222; color:white; text-align:center;">
        <h2>Raposa Mecanica - Mascara</h2>
        <img src="/video" width="640" height="480">
    </body>
    </html>
    """

@app.route("/video")
def video():
    return Response(
        gerar_video(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, threaded=True)
