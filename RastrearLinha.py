import numpy as np
from time import sleep

class Seguidor():
    def __init__(self, tamx, tamy, eixoBusca):
        self.TAM_X = tamx - 1
        self.TAM_Y = tamy
        self.CENTRO_TELA = int((self.TAM_X + 1) / 2)
        self.frame = []
        
        #CALIBRAR
        self.menorValor = 999
        self.maiorValor = 0
        self.corteLinha = 0
        self.centroLinha = 0
        
        #LINHA
        self.EIXO_BUSCA = eixoBusca
        self.EIXO_CURVA = self.EIXO_BUSCA - 55
        self.EIXO_TESTE_CURVA = 80
        self.ultimaPosicao = self.TAM_X
        self.tamanhoLinha = 0
        
        self.distanciaCurva = 140
        self.curvaEsquerda = 0
        self.curvaDireita = 0
        
        self.valorSensorEsquerda = 0
        self.valorSensorDireita = 0
        self.valorSensorSuperior = 0
        
    def calibrar(self):
        for posicao in np.arange(self.TAM_X, 1, -1):
            valor = self.getLuminosidade(posicao, self.EIXO_BUSCA)
            if valor < self.menorValor:
                self.menorValor = valor
            elif valor > self.maiorValor:
                self.maiorValor = valor
  
        self.corteLinha = self.menorValor + 50

        posicao = self.TAM_X
        while self.getLuminosidade(posicao, self.EIXO_BUSCA) > self.corteLinha:
            posicao -= 1
                
        comecoLinha = posicao    
        while self.getLuminosidade(posicao, self.EIXO_BUSCA) <= self.corteLinha:
            posicao -= 1 
                
        self.tamanhoLinha = comecoLinha - posicao
        self.centroLinha = self.tamanhoLinha / 2
        
    def linha(self, busca):
        posicao = self.encontrarLinha(busca)
        
        if type(posicao) != type(False): 
            if posicao >= self.CENTRO_TELA:
                while self.getLuminosidade(posicao, busca) <= self.corteLinha and posicao > 0:
                    posicao -= 5
                posicao += self.centroLinha
                
            else:
                while self.getLuminosidade(posicao, busca) <= self.corteLinha and posicao < self.TAM_X:
                    posicao += 5
                posicao -= self.centroLinha

            
            self.ultimaPosicao = int(posicao)
            
            self.curvaEsquerda = self.ultimaPosicao - self.distanciaCurva
            self.curvaDireita = self.ultimaPosicao + self.distanciaCurva
     
            self.valorSensorEsquerda = self.getLuminosidade(self.curvaEsquerda -  25, busca)
            self.valorSensorDireita = self.getLuminosidade(self.curvaDireita - 25, busca)
            self.valorSensorSuperior = self.getLuminosidade(self.ultimaPosicao, busca - self.tamanhoLinha - 20)
            return True
        
        return False
    
    def encontrarLinha(self, busca):
        posicao = 0
        
        for posicao in np.arange(self.CENTRO_TELA, -1, -80):
            posicaoDireita = (self.CENTRO_TELA - posicao) + self.CENTRO_TELA

            if self.getLuminosidade(posicao, busca) < self.corteLinha:
                return posicao
            
            elif self.getLuminosidade(posicaoDireita, busca) <= self.corteLinha:
                return posicaoDireita
            
        return False
           
    def getLuminosidade(self, x, y, excessao=255):
        if x >= 0 and x < 640:
            rgb_value = self.frame[y, x]
            return rgb_value
        return excessao
    
    