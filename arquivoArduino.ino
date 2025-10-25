#include <Servo.h>
#include <ControleMotores.h>

short velocidadeMotores = 160;
const byte PORTA_MOTORES[4] = {1, 2, 3, 4};

ControleMotores motores(PORTA_MOTORES);

void setup() {
  Serial.begin(2000000);
}

void loop() {
  if (Serial.available() >= 4){
    byte dados[4];
    for (byte i = 0; i < 4; i++) {
      dados[i] = Serial.read();
    }
    int rasp;
    memcpy(&rasp, dados, sizeof(rasp));
    if (rasp > -450 && rasp < 450){
      if (rasp == 0){
        velocidadeMotores = 255;
      }else{
        velocidadeMotores = 160;
      }
      //Serial.println("VELOCIDADE ESQUERDA: " + (String) constrain(velocidadeMotores + rasp, -255, 255));
      //Serial.println("VELOCIDADE DIREITA: " + (String) constrain(velocidadeMotores - rasp, -255, 255));
      motores.acionar(velocidadeMotores + rasp, velocidadeMotores - rasp);
      
    }else{
      rasp -= 500;
      if (rasp == 1){ //VERDE ESQUERDA
        //Serial.print("VERDE ESQUERDA");
      }else if (rasp == 2){ //VERDE DIREITA
        //Serial.println("VERDE DIREITA");
      }else if (rasp == 3){ //CURVA ESQUERDA
        //Serial.println("CURVA ESQUERDA");
      }else if (rasp == 4){ //CURVA DIREITA
        //Serial.println("CURVA DIREITA");
      }else if (rasp == 5){ //INTERCESSAO
        //Serial.println("INTERCESSAO");
      }else if (rasp == 6){
        //Serial.println("DESLIGAR MOTORES");
        motores.parado();
      }
    }
  }
}
