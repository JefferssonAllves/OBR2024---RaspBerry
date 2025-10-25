import serial
import subprocess

class Arduino():
    def __init__(self, porta, velocidade, sketch):
        with open(sketch + 'Main.ino', 'rb') as fileAtual, open('./arquivoArduino.ino', 'rb') as fileArduino:
            arquivosIguais = fileAtual.read() == fileArduino.read()

        if not arquivosIguais:
            with open(sketch + 'Main.ino', 'r') as fileAtual, open('./arquivoArduino.ino', 'w+') as fileArduino:
                arquivoAtual = fileAtual.readlines()
                for linha in arquivoAtual:
                        fileArduino.write(linha)
                        
                compilarSketch = subprocess.run(["arduino-cli", "compile", "-b", "arduino:avr:uno", sketch])
                uploadSkecth = subprocess.run(["arduino-cli", "upload", "-p", porta, "--fqbn", "arduino:avr:uno", sketch])
        
        self.conexao = serial.Serial(porta, velocidade)      
        
    def controleMotores(self, valor):
        self.conexao.write(valor.to_bytes(4, byteorder='little', signed=True))
        self.conexao.flush()
        
    def controleFuncoes(self, valor):
        valor += 500
        self.conexao.write(valor.to_bytes(4, byteorder='little', signed=True))
        self.conexao.flush()
        
    def close(self):
        self.controleFuncoes(6);
        self.conexao.flush()
        self.conexao.close()
