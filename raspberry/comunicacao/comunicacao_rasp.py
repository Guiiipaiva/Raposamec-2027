import serial
import time
from pathlib import Path

def conectar_spike():
    PORTA_USB = '/dev/ttyACM0'  # Para o rasp vira isso esquisito

    # Código Python que será injetado direto no SPIKE Prime via USB
    # O pareamento dos motores é definido em spike/main.py.
    caminho_codigo = (
        Path(__file__).resolve().parents[2]
        / "spike"
        / "main.py"
    )

    CODIGO_ROBO = caminho_codigo.read_text(
        encoding="utf-8"
    )


    print("Conectando ao SPIKE Prime...")
    hub_usb = serial.Serial(
        PORTA_USB,
        115200,
        timeout=1,
        write_timeout=0.5
    )
    try:
        return _enviar_programa(hub_usb, CODIGO_ROBO)
    except BaseException:
        hub_usb.close()
        raise


def _enviar_programa(hub_usb, CODIGO_ROBO):
    time.sleep(1)

    # 1. Para qualquer programa atual e entra no modo REPL
    hub_usb.write(b'\x03\x03')
    time.sleep(0.5)

    # 2. Entra no modo "Paste" (Ctrl+E) e envia o código em pequenos blocos
    print("Enviando código de controle para o robô...")
    hub_usb.write(b'\x05')
    time.sleep(0.2)

    dados_codigo = CODIGO_ROBO.encode('utf-8')
    tamanho_bloco = 64  # Evita estouro do buffer serial do SPIKE Prime

    for i in range(0, len(dados_codigo), tamanho_bloco):
        hub_usb.write(dados_codigo[i:i + tamanho_bloco])
        time.sleep(0.05)  # Pausa para o Hub processar o buffer

    time.sleep(0.2)
    hub_usb.write(b'\x04')  # Executa (Ctrl+D)
    time.sleep(1.5)

    # Lê a resposta do Hub para confirmar se houve algum erro real
    limite = time.monotonic() + 6
    resposta = ""

    while time.monotonic() < limite:

        resposta += hub_usb.read_all().decode(
            "utf-8", errors="ignore"
        )

        if "Traceback" in resposta:
            raise RuntimeError(resposta)

        if "ROBO_PRONTO" in resposta.splitlines():
            print("SPIKE pronto!")
            return hub_usb

        time.sleep(0.05)
    raise RuntimeError("SPIKE não confirmou a inicialização")


def encerrar_spike(hub_usb):

    if hub_usb is None:
        return

    try:
        if hub_usb.is_open:
            hub_usb.write(b"PARAR\r\n")
            time.sleep(0.2)

    except serial.SerialException as erro:
        print("Falha ao enviar PARAR:", erro)

    finally:
        if hub_usb.is_open:
            hub_usb.close()

    print("Conexão USB encerrada.")
