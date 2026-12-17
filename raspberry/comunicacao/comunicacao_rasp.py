import serial
import time

PORTA_USB = 'COM8'  # Confirme se continua sendo COM8

# Código Python que será injetado direto no SPIKE Prime via USB
# ATENÇÃO: Ajuste port.A (Esquerda) e port.B (Direita) se seus motores estiverem em outras portas
CODIGO_ROBO = """import sys, uselect
from hub import port, light_matrix
import motor_pair, runloop

motor_pair.unpair(motor_pair.PAIR_1)
motor_pair.pair(motor_pair.PAIR_1, port.A, port.B)

poll_obj = uselect.poll()
poll_obj.register(sys.stdin, uselect.POLLIN)

KP = 1.0
VELOCIDADE_BASE = 100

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
                    await motor_pair.move_for_degrees(motor_pair.PAIR_1, 720, -100, velocity=VELOCIDADE_BASE)
                elif partes[1] == "DIR":
                    await motor_pair.move_for_degrees(motor_pair.PAIR_1, 720, 100, velocity=VELOCIDADE_BASE)
                else:
                    await motor_pair.move_for_degrees(motor_pair.PAIR_1, 1440, 0, velocity=VELOCIDADE_BASE)
            elif partes[0] == "PARAR":
                motor_pair.stop(motor_pair.PAIR_1)
                break
        direcao = max(-100, min(100, int(erro * KP)))
        motor_pair.move(motor_pair.PAIR_1, direcao, velocity=VELOCIDADE_BASE)
        await runloop.sleep_ms(20)

runloop.run(main())
"""


print("Conectando ao SPIKE Prime...")
hub_usb = serial.Serial(PORTA_USB, 115200, timeout=1)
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
resposta = hub_usb.read_all().decode('utf-8', errors='ignore')
if "Traceback" in resposta:
    print("\n[ERRO NO ROBÔ]:\n", resposta)
else:
    print("Código carregado com sucesso no robô!")

try:
    while True:
        print("\n--- TESTE DE DIREÇÃO PID ---")
        print("Digite 0 (Reto), -50 (Esquerda), 50 (Direita) ou 'sair':")
        comando = input("Enviar erro: ").strip()
        
        if comando.lower() == 'sair':
            break
            
        mensagem = comando + '\r\n'
        hub_usb.write(mensagem.encode('utf-8'))
        print(f"Enviado: {comando}")

except KeyboardInterrupt:
    print("\nEncerrando...")
finally:
    try:
        if hub_usb.is_open:
            hub_usb.write(b"PARAR\r\n")
            time.sleep(0.2)
            hub_usb.write(b'\x03') # Para os motores imediatamente
            time.sleep(0.2)
            hub_usb.close()
    except Exception:
        pass
    print("Conexão USB encerrada com segurança.")
