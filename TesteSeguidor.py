from RastrearLinha import Seguidor
import cv2

cap = cv2.VideoCapture(0)
seguidor = Seguidor(640, 480, 410)

ok, frame = cap.read()   
seguidor.frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
seguidor.calibrar()

while True:
    ok, frame = cap.read()
    seguidor.frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    if seguidor.linha(seguidor.EIXO_BUSCA):
        pass
    else:
        print(seguidor.linha(80))
        
    
    cv2.circle(frame, (seguidor.ultimaPosicao, seguidor.EIXO_BUSCA), 1, (255,255,255), 5)
    cv2.circle(frame, (seguidor.ultimaPosicao, 80), 1, (255,255,255), 5)
    
    cv2.line(frame, (80, 0), (80, 640), (255, 255, 255), 1)
    cv2.line(frame, (560, 0), (560, 640), (255, 255, 255), 1)
    
    cv2.imshow("Janela", seguidor.frame)
    cv2.waitKey(1)
    
    #verdeEsquerda, verdeDireita, intercessao
    #curvaEsquerda, curvaDireita, gap, fitaResgate
    
    #teste se ha continuação da linha
        #se tiver, procurar o verde (verdeEsquerda, verdeDireita, beco)
            #sem verde, intercessão
        #sem continuação de linha, efetuar curva