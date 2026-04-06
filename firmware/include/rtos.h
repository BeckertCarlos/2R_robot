#pragma once

    #include <Arduino.h>
    #include "freertos/FreeRTOS.h"
    #include "freertos/task.h"
    #include "modbus.h"
    #include "motor.h"

    extern ModbusIP mb;
    extern Servo servo1;
    extern Servo servo2;

    void vRtosInit(void);

    void vControlTask(void *pvParameters);

    void vComTask(void *pvParameters);
