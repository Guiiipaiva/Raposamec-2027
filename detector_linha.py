import cv2
from flask import Flask, Response

from raspberry.visao.camera import (
    iniciar_camera,
    capturar_frame,
    encerrar_camera
)


from raspberry.visao.linha import (
    detectar_linha,
    analisar_segmentos,
    detectar_interseccao
)

from raspberry.visao.cores import (
    detectar_verde,
    encontrar_regioes_verdes,
    identificar_lado_verde
)

from raspberry.comunicacao.comunicacao_rasp import conectar_spike, encerrar_spike

app = Flask(__name__)

#cria e cofigura a camera
camera = iniciar_camera()
spike = conectar_spike()

def gerar_video():
    while True:

        #captura a imagem
        frame = capturar_frame(camera)
        visualizacao = frame.copy()

        # Detecta a linha preta
        (
            centroInferior, centroSuperior, ySuperior, yInferior,
            erroNormal, deltax, mascara, retanguloINF, retanguloSUP,
            angulo, quantidadeInferior, quantidadeSuperior,
            contornosInferior, contornosSuperior,
            countPreto1, countPreto2, countPreto3, countPreto4, countPreto5
        ) = detectar_linha(frame)

        segmentos1 = analisar_segmentos(mascara, 220)
        segmentos2 = analisar_segmentos(mascara, 235)
        segmentos3 = analisar_segmentos(mascara, 250)
        segmentos4 = analisar_segmentos(mascara, 265)
        segmentos5 = analisar_segmentos(mascara, 280)


        correcao = int(erroNormal * 100)
        mensagem = f"E {correcao}\r\n".encode("utf-8")
        try:
            spike.write(mensagem)
        except KeyboardInterrupt:
            print("Encerrado pelo usuário")
            encerrar_spike(spike)

        # Detecta as regiões verdes
        mascaraVerde = detectar_verde(frame)
        regioesVerdes = encontrar_regioes_verdes(mascaraVerde)

        # Identifica o lado de cada região verde em relação à linha
        ladosVerdes = identificar_lado_verde(
            regioesVerdes,
            mascara
        )

        for centroX, centroY, area in regioesVerdes:
            cv2.circle(
                visualizacao,
                (centroX, centroY),
                6,
                (0, 255, 0),
                -1
            )

        leituras = [
            (220, segmentos1),
            (235, segmentos2),
            (250, segmentos3),
            (265, segmentos4),
            (280, segmentos5)
        ]

        possuiInterseccao = detectar_interseccao(leituras)

        for y in [220, 235, 250, 265, 280]:
            cv2.line(
                visualizacao,
                (0, y),
                (639, y),
                (0, 255, 255),
                1
            )

        for y, segmentos in leituras:
            for inicio, fim, largura in segmentos:

                cv2.line(
                    visualizacao,
                    (inicio, y),
                    (fim, y),
                    (0, 0, 255),
                    3
                )

                cv2.putText(
                    visualizacao,
                    str(largura),
                    (inicio, y - 5),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.4,
                    (255, 255, 255),
                    1
                )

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
        
        cv2.putText(visualizacao,
            f"erro: {erroNormal}",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255,255,255),
            2)
        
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
    try:
        app.run(host="0.0.0.0", port=8000, threaded=True)

    except KeyboardInterrupt:
        print("Servidor encerrado pelo usuário")

    finally:
        encerrar_spike(spike)
        encerrar_camera(camera)
        print("Recursos encerrados")
