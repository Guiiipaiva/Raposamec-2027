# Giros experimentais da estrutura-projeto

Referência preservada do commit d345f065. O Raspberry envia apenas E e PARAR na integração v1.1. O programa ativo está em spike/main.py. Antes de ativar V, adaptar os giros para verificar PARAR e o watchdog a cada ciclo e validar sentido, ângulos e limite de tempo no robô. O trecho antigo abaixo bloqueia a leitura USB durante o giro.

```python
import sys, uselect
from hub import port, light_matrix, motion_sensor
import motor_pair, runloop

motor_pair.unpair(motor_pair.PAIR_1)
motor_pair.pair(motor_pair.PAIR_1, port.B, port.A)

poll_obj = uselect.poll()
poll_obj.register(sys.stdin, uselect.POLLIN)

KP = 2.0
VELOCIDADE_BASE = 500

async def main():
    light_matrix.write("OK")
    erro = 0
    while True:
        if poll_obj.poll(0):
            linha = sys.stdin.readline().strip()
            partes = linha.split()
            if not partes:
                continue
            if partes[0] == "E" and len(partes) > 1:
                try:
                    erro = int(float(partes[1]))
                except ValueError:
                    pass
            elif partes[0] == "V" and len(partes) > 1:
                if partes[1] == "ESQ":
                    motion_sensor.reset_yaw(0)
                    await runloop.sleep_ms(50)
                    await motor_pair.move(motor_pair.PAIR_1, -100, velocity=VELOCIDADE_BASE)
                    while True:
                        yaw, pitch, roll = motion_sensor.tilt_angles()
                        angulo_guinada = yaw * -0.1
                        await runloop.sleep_ms(100)
                        if angulo_guinada > 90:
                            break
                elif partes[1] == "DIR":
                    motion_sensor.reset_yaw(0)
                    await runloop.sleep_ms(50)
                    await motor_pair.move(motor_pair.PAIR_1, 100, velocity=VELOCIDADE_BASE)
                    while True:
                        yaw, pitch, roll = motion_sensor.tilt_angles()
                        angulo_guinada = yaw * -0.1
                        await runloop.sleep_ms(100)
                        if angulo_guinada < -90:
                            break
                else:
                    motion_sensor.reset_yaw(0)
                    await runloop.sleep_ms(50)
                    await motor_pair.move(motor_pair.PAIR_1, 100, velocity=VELOCIDADE_BASE)
                    while True:
                        yaw, pitch, roll = motion_sensor.tilt_angles()
                        angulo_guinada = yaw * -0.1
                        await runloop.sleep_ms(100)
                        if angulo_guinada > 180:
                            break
            elif partes[0] == "PARAR":
                motor_pair.stop(motor_pair.PAIR_1)
                break
        direcao = (max(-100, min(100, int(erro * KP)))) * -1
        motor_pair.move(motor_pair.PAIR_1, direcao, velocity=VELOCIDADE_BASE)
        await runloop.sleep_ms(20)
runloop.run(main())
```
