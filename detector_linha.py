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

    #evita que essas variaveis nunca sejam criadas
    centroSuperior = None
    momentosSUP = None
    retanguloSUP = None

    if contornosSuperior:
        maior_contornoSUP = max(contornosSuperior, key=cv2.contourArea)
        xSUP, ySUP, larguraSUP, alturaSUP = cv2.boundingRect(maior_contornoSUP)
        momentosSUP = cv2.moments(maior_contornoSUP)

        retanguloSUP = (xSUP, ySUP, larguraSUP, alturaSUP)

        if momentosSUP["m00"] > 0:
            centroSuperior = int(momentosSUP["m10"] / momentosSUP["m00"])

    #acha o maior contorno e calcula o tamanho e posição do retangulo indicador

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
            
            #calcula o erro de acordo com a distancia da linha do centro
            erro =  centroInferior - 320
            erroNormal = erro / (frame.shape[1] / 2)

    return centroInferior, centroSuperior, erroNormal, mascara, retanguloINF, retanguloSUP

def gerar_video():
    while True:

        #captura a imagem
        frame = camera.capture_array()
        visualizacao = frame.copy()

        centroInferior, centroSuperior, erroNormal, mascara, retanguloINF, retanguloSUP = detectar_linha(frame)

        #desenha o retangulo que mostra onde o rasp esta lendo
        cv2.rectangle(visualizacao, (0, 300), (639, 479), (255,0,0), 2)
        
        if erroNormal is not None:
            cv2.putText(visualizacao
                        , f"erro: {erroNormal}"
                        , (10, 30)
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

        #posiciona a linha central que segue a linha da pista 
        if centroInferior is not None:
            cv2.circle(visualizacao, (centroInferior,390), 6, (0, 255, 0), -1)


        if retanguloSUP is not None:
            #desempacota o retangulo
            x, y, largura, altura = retanguloSUP

            #cria um retangulo de acordo com as cordenadas e proporções da linha
            cv2.rectangle(visualizacao
                          , (x, y +200)
                          , (x + largura, y + 200 + altura)
                          , (255,0,0), 4)

        #posiciona a linha central que segue a linha da pista 
        if centroSuperior is not None:
            cv2.circle(visualizacao, (centroSuperior,250), 6, (255, 0, 0), -1)

        sucesso, imagem = cv2.imencode(".jpg", visualizacao)

        if not sucesso:
            continue

        dados = imagem.tobytes()

        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n"
            + dados + b"\r\n"
        )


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
