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
    roi = mascara[300:480, :]

    #acha os contornos das linhas
    contornos, hierarquia = cv2.findContours(
        roi, 
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )
    #acha o maior contorno e calcula o tamanho e posição do retangulo indicador
    if contornos:
        maior_contorno = max(contornos, key=cv2.contourArea)
        x, y, largura, altura = cv2.boundingRect(maior_contorno)
        momentos = cv2.moments(maior_contorno)

    else:
        return None, mascara, None

    #se houver branco na imagem ela calcula a linha cinza
    if momentos["m00"] > 0:
        centrox = int(momentos["m10"] / momentos["m00"])
        return centrox, mascara, (x,y,largura,altura)

    else:
        return None, mascara, None

def gerar_video():
    while True:

        #captura a imagem
        frame = camera.capture_array()

        centrox, mascara, retangulo = detectar_linha(frame)

        #desenha o retangulo que mostra onde o rasp esta lendo
        cv2.rectangle(mascara, (0, 300), (639, 479), 127, 2)

        if retangulo is not None:
            #desempacota o retangulo
            x, y, largura, altura = retangulo

            #cria um retangulo de acordo com as cordenadas e proporções da linha
            cv2.rectangle(mascara, (x, y +300)
                          , (x + largura, y + 300 + altura)
                          , 127, 4)

        #posiciona a linha central que segue a linha da pista 
        if centrox is not None:
            cv2.line(mascara, (centrox, 0), (centrox, 480), 127, 2)

        sucesso, imagem = cv2.imencode(".jpg", mascara)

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
