import cv2
import RPi.GPIO as pin
from time import sleep

pin.setmode(pin.BOARD)
pin.setup(16, pin.IN, pin.PUD_UP)

cap = cv2.VideoCapture(0)

numero_imagem = 0
while True:
    ok, frame = cap.read()
    
    if pin.input(16) == 0:
        cv2.imwrite('datasets/' + str(numero_imagem) + '.jpg', frame)
        numero_imagem += 1
        sleep(1)
        
    cv2.imshow("JANELA", frame)
    cv2.waitKey(1)
