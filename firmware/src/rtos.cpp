#include "rtos.h"
#include "modbus.h"
#include "motor.h"

bool trigger_last = false;
float theta1 = 0;
float theta2 = 0;

TaskHandle_t controlTaskHandle = NULL;
TaskHandle_t comTaskHandle = NULL;

void vRtosInit(void){

  xTaskCreate(
      vControlTask,
      "Control Task",
      4096,
      NULL,
      1,
      &controlTaskHandle
    );

    xTaskCreate(
      vComTask,
      "Communication Task",
      4096,
      NULL,
      1,
      &comTaskHandle
    );
}

void vControlTask(void *pvParameters) {

    while (true) {
        // Espera notificação
        ulTaskNotifyTake(pdTRUE, portMAX_DELAY);

        // Lê valores do Modbus
        theta1 = mb.Hreg(REG_THETA1);
        theta2 = mb.Hreg(REG_THETA2);

        Serial.println("Movendo servos...");
        Serial.print("Theta1: "); Serial.println(theta1);
        Serial.print("Theta2: "); Serial.println(theta2);

        // Movimentação dos motores
        digitalWrite(2, HIGH);
        delay(pdMS_TO_TICKS(2000));
        digitalWrite(2, LOW);

        // Reseta trigger
        mb.Hreg(REG_TRIGGER, 0);
    }
}

void vComTask(void *pvParameters){
  
  while(true){
    mb.task();
    bool trigger_now = mb.Hreg(REG_TRIGGER);

    // Detecta borda de subida (0 -> 1)
    if (trigger_now && !trigger_last) {
        Serial.println("Comando recebido!");
        xTaskNotifyGive(controlTaskHandle);
    }

    trigger_last = trigger_now;
    vTaskDelay(pdMS_TO_TICKS(10));
  }
}
