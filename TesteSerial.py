from Serial import Arduino
from time import sleep
from random import randint

arduino = Arduino("/dev/ttyACM0", 2000000, "/home/dietpi/Arduino/Main/")


    
arduino.close()