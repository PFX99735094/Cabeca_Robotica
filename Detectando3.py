import cv2
import serial
import time
from cvzone.ColorModule import ColorFinder
import cvzone

# --- 1. CONFIGURAÇÃO INICIAL E DA CÂMERA ---
try:
    # Substitua 'COM8' pela porta serial correta do seu Arduino
    # DICA: Em sistemas Linux, a porta pode ser algo como '/dev/ttyACM0'
    arduino_port = serial.Serial('COM8', 9600, timeout=1)
    print("Conexão serial estabelecida com o Arduino.")
    time.sleep(2)  # Espera o Arduino reiniciar
except serial.SerialException as e:
    print(f"Erro ao abrir a porta serial: {e}")
    print("Verifique se o Arduino está conectado e a porta serial está correta.")
    exit()

# Configuração da Detecção de Cores
# Estes valores correspondem à cor amarela. Ajuste conforme necessário.
hsvValues = {'hmin': 20, 'smin': 100, 'vmin': 100, 'hmax': 30, 'smax': 255, 'vmax': 255}
myColorFinder = ColorFinder(False)

# Inicializa a câmera
video = cv2.VideoCapture(0)
video.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
video.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

# --- 2. VARIÁVEIS DE CONTROLE E AJUSTE FINO ---
# Posição inicial dos servos
horizontal_pos = 90
vertical_pos = 90

# Define uma "banda morta" para evitar movimentos erráticos dos servos
# O servo só se move se o objeto estiver fora desta margem
deadband_x = 150
deadband_y = 155

# Fator de ponderação para suavizar o movimento.
# Diminua este valor para movimentos mais lentos.
factor = 0.15

# Limite de velocidade de movimento para evitar picos de corrente.
# Diminua este valor para evitar movimentos bruscos.
max_speed = 2

# Envia a posição inicial para o Arduino
try:
    comando = f"{horizontal_pos},{vertical_pos}\n".encode()
    arduino_port.write(comando)
except serial.SerialException as e:
    print(f"Erro ao enviar posição inicial para o servo: {e}")

# --- 3. LOOP PRINCIPAL DE RASTREAMENTO ---
while True:
    _, img = video.read()
    if not _:
        break
    img = cv2.flip(img, 1)  # Inverte a imagem horizontalmente
    imgShow = img.copy()
    hVideo, wVideo, _ = img.shape

    # Desenha o centro da tela e a banda morta para visualização
    cv2.line(imgShow, (0, int(hVideo / 2)), (wVideo, int(hVideo / 2)), (0, 255, 0), 2)
    cv2.line(imgShow, (int(wVideo / 2), 0), (int(wVideo / 2), hVideo), (0, 255, 0), 2)

    cv2.rectangle(imgShow, (int(wVideo / 2) - deadband_x, int(hVideo / 2) - deadband_y),
                  (int(wVideo / 2) + deadband_x, int(hVideo / 2) + deadband_y), (255, 0, 255), 2)

    # Detecta a cor
    imgColor, mask = myColorFinder.update(img, hsvValues)
    imgContour, contours = cvzone.findContours(img, mask, minArea=800)

    if contours:
        cx, cy = contours[0]['center']

        # Desenha um círculo no centro do objeto rastreado
        cv2.circle(imgShow, (cx, cy), 5, (0, 255, 0), -1)

        # Mapeia as coordenadas do centro para os ângulos dos servos (0-180)
        # Calcula a diferença do centro do objeto para o centro da tela
        dx = cx - (wVideo / 2)
        dy = cy - (hVideo / 2)

        # Lógica de controle com ponderação e limite de velocidade
        new_horizontal_pos = horizontal_pos
        new_vertical_pos = vertical_pos

        if abs(dx) > deadband_x:
            # Calcula o movimento proporcional à distância do centro
            move_x = dx * factor
            # Limita a velocidade
            move_x = max(-max_speed, min(max_speed, move_x))
            new_horizontal_pos += move_x

        if abs(dy) > deadband_y:
            # Calcula o movimento proporcional à distância do centro
            move_y = dy * factor
            # Limita a velocidade
            move_y = max(-max_speed, min(max_speed, move_y))
            # Ajusta a direção para o servo de inclinação
            new_vertical_pos += move_y

        # Limita os ângulos para a faixa segura (0 a 180)
        new_horizontal_pos = max(0, min(180, new_horizontal_pos))
        new_vertical_pos = max(0, min(180, new_vertical_pos))

        # Envia os comandos apenas se a posição mudou
        if abs(new_horizontal_pos - horizontal_pos) > 1 or abs(new_vertical_pos - vertical_pos) > 1:
            horizontal_pos = new_horizontal_pos
            vertical_pos = new_vertical_pos

            comando = f"{int(horizontal_pos)},{int(vertical_pos)}\n".encode()
            try:
                arduino_port.write(comando)
                print(f"Enviando: {int(horizontal_pos)}, {int(vertical_pos)}")
            except serial.SerialException as e:
                print(f"Erro ao enviar comando: {e}")

    # Exibe a imagem processada
    cv2.imshow('img', imgShow)

    # Sai do loop ao pressionar a tecla 'ESC'
    k = cv2.waitKey(1) & 0xff
    if k == 27:
        break

# --- 4. LIBERAÇÃO DE RECURSOS ---
video.release()
cv2.destroyAllWindows()
if arduino_port.is_open:
    arduino_port.close()