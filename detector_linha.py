import cv2

from flask import Flask, Response

from threading import Thread, Event, Condition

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

parar = Event()
condicao = Condition()

ultimo_frame = None
numero_frame = 0

# Inicializadas uma vez no bloco principal
camera = None
spike = None

def processar_video():

    while not parar.is_set():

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

        correcao = int(erroNormal * 100)
        mensagem = f"E {correcao}\r\n".encode("utf-8")

        if parar.is_set():
            break

        spike.write(mensagem)

        # Analisa os segmentos das cinco leituras
        segmentos1 = analisar_segmentos(mascara, 220)
        segmentos2 = analisar_segmentos(mascara, 235)
        segmentos3 = analisar_segmentos(mascara, 250)
        segmentos4 = analisar_segmentos(mascara, 265)
        segmentos5 = analisar_segmentos(mascara, 280)

        leituras = [
            (220, segmentos1),
            (235, segmentos2),
            (250, segmentos3),
            (265, segmentos4),
            (280, segmentos5)
        ]

        possuiInterseccao = detectar_interseccao(leituras)

        # Detecta as regiões verdes
        mascaraVerde = detectar_verde(frame)
        regioesVerdes = encontrar_regioes_verdes(mascaraVerde)

        # Identifica o lado de cada região verde em relação à linha
        ladosVerdes = identificar_lado_verde(
            regioesVerdes,
            mascara
        )

        # Desenha os centros das regiões verdes
        for centroX, centroY, area in regioesVerdes:
            cv2.circle(
                visualizacao,
                (centroX, centroY),
                6,
                (0, 255, 0),
                -1
            )

        # ==========================================
        # MINIATURA DA MÁSCARA VERDE
        # ==========================================

        # Converte a máscara para RGB
        mascaraRGB = cv2.cvtColor(
            mascaraVerde,
            cv2.COLOR_GRAY2RGB
        )

        # Reduz a máscara para 160x120 pixels
        mascaraMini = cv2.resize(
            mascaraRGB,
            (160, 120)
        )

        # Posiciona a miniatura no canto superior direito
        visualizacao[0:120, 480:640] = mascaraMini

        # ==========================================

        # Desenha as cinco linhas de leitura
        for y in [220, 235, 250, 265, 280]:
            cv2.line(
                visualizacao,
                (0, y),
                (639, y),
                (0, 255, 255),
                1
            )

        # Desenha os segmentos encontrados em cada leitura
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

        # Desenha os contornos encontrados
        cv2.drawContours(
            visualizacao,
            contornosSuperior,
            -1,
            (255, 0, 0),
            2,
            offset=(0, 200)
        )

        cv2.drawContours(
            visualizacao,
            contornosInferior,
            -1,
            (125, 125, 0),
            2,
            offset=(0, 300)
        )

        # Desenha a região inferior analisada
        cv2.rectangle(
            visualizacao,
            (0, 300),
            (639, 479),
            (255, 0, 0),
            2
        )

        # Mostra o estado da interseção
        cv2.putText(
            visualizacao,
            f"Interseccao: {possuiInterseccao}",
            (10, 220),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 255),
            2
        )

        # Mostra o erro calculado
        cv2.putText(
            visualizacao,
            f"erro: {erroNormal}",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        # Mostra o ângulo da linha
        if angulo is not None:
            cv2.putText(
                visualizacao,
                f"angulo: {angulo:.2f}",
                (10, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )

        # Desenha o retângulo inferior
        if retanguloINF is not None:
            x, y, largura, altura = retanguloINF

            cv2.rectangle(
                visualizacao,
                (x, y + 300),
                (x + largura, y + 300 + altura),
                (0, 255, 0),
                4
            )

        if yInferior is not None:
            cv2.circle(
                visualizacao,
                (centroInferior, yInferior + 300),
                6,
                (0, 255, 0),
                -1
            )

        # Liga os centros da linha superior e inferior
        if (
            centroSuperior is not None
            and centroInferior is not None
            and ySuperior is not None
            and yInferior is not None
        ):
            cv2.line(
                visualizacao,
                (centroSuperior, ySuperior + 200),
                (centroInferior, yInferior + 300),
                (255, 0, 0),
                4
            )

        # Desenha o retângulo superior
        if retanguloSUP is not None:
            x, y, largura, altura = retanguloSUP

            cv2.rectangle(
                visualizacao,
                (x, y + 200),
                (x + largura, y + 200 + altura),
                (255, 0, 0),
                4
            )

        if ySuperior is not None:
            cv2.circle(
                visualizacao,
                (centroSuperior, ySuperior + 200),
                6,
                (255, 0, 0),
                -1
            )

        # Codifica a imagem para transmissão
        sucesso, imagem = cv2.imencode(".jpg", visualizacao)

        if not sucesso:
            continue

        dados = imagem.tobytes()

        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n"
            + dados + b"\r\n"
        )


def executar_controle():

    global ultimo_frame, numero_frame

    try:
        for frame in processar_video():

            with condicao:
                ultimo_frame = frame
                numero_frame += 1
                condicao.notify_all()

    except Exception as erro:
        print("erro no processamento:", erro)

    finally:
        parar.set()

        with condicao:
            condicao.notify_all()

        try:
            encerrar_spike(spike)

        finally:
            encerrar_camera(camera)

def gerar_video():

    ultimo_numero = 0

    while not parar.is_set():
        with condicao:

            condicao.wait_for(
                lambda: numero_frame != ultimo_numero
                or parar.is_set()
            )

            if parar.is_set():
                return

            frame = ultimo_frame
            ultimo_numero = numero_frame

        yield frame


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

    thread_controle = None

    try:
        camera = iniciar_camera()
        spike = conectar_spike()

        thread_controle = Thread(
            target=executar_controle,
            daemon=True
        )

        thread_controle.start()

        app.run(
            host="0.0.0.0",
            port=8000,
            threaded=True,
            use_reloader=False
        )

    finally:
        parar.set()

        with condicao:
            condicao.notify_all()

        if (thread_controle is not None
                and thread_controle.ident is not None):

            thread_controle.join(timeout=3)

            if thread_controle.is_alive():
                print("A thread não encerrou no prazo esperado")

        else:
            try:
                encerrar_spike(spike)
            finally:
                if camera is not None:
                    encerrar_camera(camera)
