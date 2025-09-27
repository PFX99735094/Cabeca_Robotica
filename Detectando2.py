import cv2
import serial
import time
from cvzone.ColorModule import ColorFinder
import cvzone

# Configuração da Porta Serial
try:
    # Substitua 'COM6' pela porta serial correta do seu Arduino
    arduino_port = serial.Serial('COM8', 9600, timeout=1)
    print("Conexão serial estabelecida com o Arduino.")
except serial.SerialException as e:
    print(f"Erro ao abrir a porta serial: {e}")
    exit()

# Configuração da Detecção de Cores
myColorFinder = ColorFinder(False)
hsvValues = {'hmin': 18, 'smin': 71, 'vmin': 140, 'hmax': 34, 'smax': 187, 'vmax': 255}


def enviar_comando_servo(porta_serial, horizontal_angulo, vertical_angulo):
    """
    Envia os ângulos para os servos horizontal e vertical para o Arduino através da porta serial.
    """
    try:
        # Formata o comando como "horizontal_ang
        # ulo,vertical_angulo\n"
        comando = f"{int(horizontal_angulo)},{int(vertical_angulo)}\n".encode()
        porta_serial.write(comando)
        time.sleep(0.05)  # Espera um pouco para a transmissão ser concluída
    except serial.SerialException as e:
        print(f"Erro ao enviar comando para o servo: {e}")


video = cv2.VideoCapture(0)

# Posição inicial dos servos
horizontal_pos = 90
vertical_pos = 90
enviar_comando_servo(arduino_port, horizontal_pos, vertical_pos)  # Envia a posição inicial

quadroCentro = 70

while True:
    _, img = video.read()
    img = cv2.flip(img, 1)
    imgShow = img.copy()
    hVideo, wVideo, _ = img.shape

    # Desenha as linhas centralizadoras
    cv2.line(imgShow, (0, int(hVideo / 2)), (wVideo, int(hVideo / 2)), (0, 255, 0), 2)
    cv2.line(imgShow, (int(wVideo / 2), 0), (int(wVideo / 2), hVideo), (0, 255, 0), 2)

    # Detecta a cor
    imgColor, mask = myColorFinder.update(img, hsvValues)
    imgContour, contours = cvzone.findContours(img, mask, minArea=800)

    if contours:
        cx, cy = contours[0]['center']
        x, y, w, h = contours[0]['bbox']
        cv2.circle(imgShow, (cx, cy), 5, (0, 255, 0), -1)
        cv2.rectangle(imgShow, (x, y), (x + w, y + h), (255, 0, 255), 2)

        ctX = int(wVideo / 2)
        ctY = int(hVideo / 2)
        cv2.rectangle(imgShow, (ctX - quadroCentro, ctY - quadroCentro), (ctX + quadroCentro, ctY + quadroCentro),
                      (255, 0, 255), 2)

        # Movimento do Servo Horizontal
        if cx < (ctX - quadroCentro):
            horizontal_pos -= 1
        elif cx > (ctX + quadroCentro):
            horizontal_pos += 1

        # Movimento do Servo Vertical
        if cy > (ctY + quadroCentro):
            vertical_pos += 1
        elif cy < (ctY - quadroCentro):
            vertical_pos -= 1

        # Limita os ângulos para evitar que os servos girem demais
        horizontal_pos = max(0, min(180, horizontal_pos))
        vertical_pos = max(0, min(180, vertical_pos))

        # Envia os comandos após os cálculos
        enviar_comando_servo(arduino_port, horizontal_pos, vertical_pos)

    cv2.imshow('img', imgShow)
    k = cv2.waitKey(1) & 0xff
    if k == 27:
        break

video.release()
cv2.destroyAllWindows()
if arduino_port.is_open:
    arduino_port.close()