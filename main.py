import cv2
import RPi.GPIO as pin
import numpy as np
from RastrearLinha import Seguidor
from Serial import Arduino
from time import sleep, time
from ultralytics import YOLO

BOTAO_PARADA = 16
cap = cv2.VideoCapture(0)

seguidor = Seguidor(640, 480, 410)
centro = 320
P = 1.6
P_REDUZIDO = 0.5
CORTE_MOTORES = 100

arduino = Arduino("/dev/ttyACM0", 2000000, "/home/dietpi/Arduino/Main/")

model = YOLO("/home/dietpi/python/OBR2024/best.pt")
model.export(format='torchscript', imgsz=640)
sleep(5)
resultados = []

debug = True
def setup():
    #Inicializar pinos do rasp
    pin.setmode(pin.BOARD)
    pin.setup(BOTAO_PARADA, pin.IN, pin.PUD_UP)
    
    #CALIBRACAO
    ok, frame = cap.read()   
    seguidor.frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    seguidor.calibrar()

    #INICIALIZAR MODELO
    results = model(frame, agnostic_nms=True)
    sleep(5)
    
def loop():
    start = time()
    try:
        while True:
            ok, frame = cap.read()
            seguidor.frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            if seguidor.linha(seguidor.EIXO_BUSCA):
                if (seguidor.valorSensorEsquerda < seguidor.corteLinha or seguidor.valorSensorDireita < seguidor.corteLinha) and time() - start >= 3.5:
                    seguimentoLinha = seguidor.encontrarLinha(seguidor.EIXO_TESTE_CURVA)
                    if type(seguimentoLinha) != type(False) and seguimentoLinha >= 80 and seguimentoLinha <= 560:
                        start = time()
                        resultados = model(frame, agnostic_nms=True)
                        
                        verdeX = []
                        verdeY = []
                        
                        if len(resultados[0]) > 0:
                            for i in np.arange(len(resultados[0])):
                                posicoes = resultados[i].boxes.xyxy
                                verdeX.append(int((posicoes[i][0] + posicoes[i][2]) / 2))
                                verdeY.append(int(posicoes[i][1]))
                       
                            if seguidor.getLuminosidade(verdeX[0], verdeY[0] - 50) <= seguidor.corteLinha:
                                if len(resultados[0]) > 1:
                                    print("BECO SEM SAIDA")
                                elif verdeX[0] < seguidor.ultimaPosicao:
                                    print("VERDE ESQUERDA")
                                    arduino.controleFuncoes(1) # VERDE ESQUERDA
                                else:
                                    print("VERDE DIREITA")
                                    arduino.controleFuncoes(2) # VERDE DIREITA
                        else:
                            print("INTERCESSAO")
                            arduino.controleFuncoes(5) # INTERCESSAO
                  
                    elif seguidor.valorSensorEsquerda < seguidor.corteLinha:
                        print("CURVA ESQUERDA")
                        arduino.controleFuncoes(3) # CURVA ESQUERDA
                    else:
                        print("CURVA DIREITA ")
                        arduino.controleFuncoes(4) # CURVA DIREITA
                    
                    #PODE SER FITA RESGATE, MAS NAO PODE SER GAP
            else:
                print("GAP")
                seguidor.linha(seguidor.EIXO_TESTE_CURVA)
                
            erro = seguidor.ultimaPosicao - seguidor.CENTRO_TELA
            arduino.controleMotores(tratarErro(erro))
            
            if debug:
                cv2.line(frame, (seguidor.CENTRO_TELA, 0), (seguidor.CENTRO_TELA, 640), (255, 255, 255), 1)
                cv2.line(frame, (65, 0), (65, 640), (255, 255, 255), 1)
                cv2.line(frame, (600, 0), (600, 640), (255, 255, 255), 1)
                
                cv2.circle(frame, (seguidor.ultimaPosicao, seguidor.EIXO_BUSCA), 1, (255,255,255), 5)
                
                cv2.circle(frame, (seguidor.curvaEsquerda, seguidor.EIXO_CURVA), 1, (255,255,255), 5)
                cv2.circle(frame, (seguidor.curvaDireita, seguidor.EIXO_CURVA), 1, (255,255,255), 5)
                cv2.circle(frame, (seguidor.ultimaPosicao, seguidor.EIXO_TESTE_CURVA), 1, (255,255,255), 5)
                
                
                cv2.putText(frame, ("ERRO = " + str(seguidor.ultimaPosicao - seguidor.CENTRO_TELA)), (seguidor.ultimaPosicao + 10, seguidor.EIXO_BUSCA), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
                
                cv2.imshow("Janela", frame)
                cv2.waitKey(1)
            
    except KeyboardInterrupt:
        pin.cleanup()
        cap.release()
        cv2.destroyAllWindows()
        arduino.close()
        print("> > > PROGRAMA ENCERRADO < < <")
        exit()

def tratarErro(erro):
    if abs(erro) > 160: #AUMENTA O PESO CASO O ROBO ESTIVER MUITO ERRADO EM RELAÇÃO A LINHA
        erro *= P    
    elif abs(erro) > CORTE_MOTORES: #EVITA O MOTOR FICAR LIGADO EM UMA VELOCIDADE QUE ELE NAO TEM FORÇA PARA SUPORTAR O PESO
        if erro > 0:
            erro = CORTE_MOTORES
        else:
            erro = -CORTE_MOTORES
    elif abs(erro) < 25: #EVITA FICAR BALANÇANDO MUITO
        erro = 0
    else: # CASO O ROBO NAO ESTEJA TAO ERRADO EM RELAÇÂO A LINHA
        erro *= P_REDUZIDO
        
    return int(erro)

if __name__ == "__main__":
    setup()
    loop()
