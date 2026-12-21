
import sys
import uselect

from time import ticks_ms, ticks_diff
from hub import port, light_matrix
import motor_pair
import runloop

motor_pair.unpair(motor_pair.PAIR_1)
motor_pair.pair(motor_pair.PAIR_1, port.B, port.A)

poll_obj = uselect.poll()
poll_obj.register(sys.stdin, uselect.POLLIN)

KP = 2.0
VELOCIDADE_BASE = 500
TIMEOUT_MS = 300


async def main():

    erro = 0
    ultimo_comando = None
    motores_ativos = False

    buffer = ""
    descartar = False

    motor_pair.stop(motor_pair.PAIR_1)

    light_matrix.write("OK")
    print("ROBO_PRONTO")

    try:
        while True:

            # RECEPCAO DOS DADOS
            for _ in range(64):

                eventos = poll_obj.poll(0)

                if not eventos or not (
                    eventos[0][1] & uselect.POLLIN
                ):
                    break

                caractere = sys.stdin.read(1)

                if not caractere:
                    break

                if caractere in ("\n", "\r"):

                    partes = (
                        buffer.split() if not descartar else []
                    )

                    buffer = ""
                    descartar = False

                    if partes == ["PARAR"]:
                        return

                    if len(partes) == 2 and partes[0] == "E":
                        try:
                            novo_erro = int(partes[1])

                            if -100 <= novo_erro <= 100:
                                erro = novo_erro
                                ultimo_comando = ticks_ms()

                        except ValueError:
                            pass

                elif not descartar:

                    if len(buffer) < 32:
                        buffer += caractere
                    else:
                        buffer = ""
                        descartar = True

            # VERIFICACAO DA COMUNICACAO
            comunicacao_ativa = (
                ultimo_comando is not None
                and ticks_diff(
                    ticks_ms(), ultimo_comando
                ) < TIMEOUT_MS
            )

            # CONTROLE DOS MOTORES
            if comunicacao_ativa:

                direcao = (
                    max(-100, min(100, int(erro * KP))) * -1
                )

                motor_pair.move(
                    motor_pair.PAIR_1,
                    direcao,
                    velocity=VELOCIDADE_BASE
                )

                motores_ativos = True

            elif motores_ativos:

                motor_pair.stop(motor_pair.PAIR_1)
                motores_ativos = False
                ultimo_comando = None

            await runloop.sleep_ms(20)

    finally:
        motor_pair.stop(motor_pair.PAIR_1)


runloop.run(main())

