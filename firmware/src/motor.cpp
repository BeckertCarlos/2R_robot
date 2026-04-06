#include "motor.h"

Servo servo1;
Servo servo2;

void vMotorInit(void){
    servo1.attach(PIN_SERVO1);
    servo2.attach(PIN_SERVO2);

    servo1.write(90);
    servo2.write(90);
}