import serial
import time

def enviar_comando_servo(porta_serial, horizontal_angulo, vertical_angulo):
    """
    Envia comandos para o Arduino para mover os servos horizontal e vertical.

    Args:
        porta_serial (serial.Serial): Objeto serial para comunicação.
        horizontal_angulo (int): Ângulo para o servo horizontal (0-180).
        vertical_angulo (int): Ângulo para o servo vertical (0-180).
    """
    try:
        # Formata o comando como "horizontal_angulo,vertical_angulo\n"
        comando = f"{horizontal_angulo},{vertical_angulo}\n".encode()
        porta_serial.write(comando)
        time.sleep(0.05)  # Espera um pouco para a transmissão
    except serial.SerialException as e:
        print(f"Erro ao enviar comando para os servos: {e}")

def main():
    """
    Função principal para controlar os servos através da porta serial.
    """
    try:
        # Substitua 'COM6' pela porta serial correta do seu Arduino
        porta_serial = serial.Serial('COM6', 9600, timeout=1)
        print("Conexão serial estabelecida com o Arduino.")

        while True:
            try:
                servo_escolha = input("Qual servo deseja testar? (h para horizontal, v para vertical, q para sair): ").lower()
                if servo_escolha == 'q':
                    break

                if servo_escolha not in ('h', 'v'):
                    print("Escolha inválida. Use 'h', 'v' ou 'q'.")
                    continue

                angulo = input(f"Digite o ângulo para o servo {servo_escolha.upper()} (0-180): ")
                angulo = int(angulo)

                if 0 <= angulo <= 180:
                    if servo_escolha == 'h':
                        enviar_comando_servo(porta_serial, angulo, 90)  # Envia angulo para horizontal, vertical fixa
                    elif servo_escolha == 'v':
                        enviar_comando_servo(porta_serial, 90, angulo)  # Envia angulo para vertical, horizontal fixa
                else:
                    print("Ângulo fora da faixa permitida (0-180).")

            except ValueError:
                print("Entrada inválida. Digite um número inteiro.")
            except KeyboardInterrupt:
                print("\nPrograma encerrado pelo utilizador.")
                break

        porta_serial.close()
        print("Conexão serial encerrada.")

    except serial.SerialException as e:
        print(f"Erro ao abrir a porta serial: {e}")

if __name__ == "__main__":
    main()
