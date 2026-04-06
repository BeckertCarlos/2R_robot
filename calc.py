import numpy as np
import sympy as sp
from pyModbusTCP.client import ModbusClient
import time

# ===================== CONFIGURAÇÕES DE REDE =====================
ESP32_IP = "192.168.4.1"
MODBUS_PORT = 502
UNIT_ID = 1

# ===================== CONFIGURAÇÕES DO ROBÔ =====================
L1_VAL = 15.0  
L2_VAL = 10.0  

# ===================== MODELO CINEMÁTICO =====================
def calculo_cinematica_inversa():
    theta1, theta2 = sp.symbols('θ1 θ2')
    l1, l2 = sp.symbols('l1 l2')

    def dh_matrix(theta, length):
        return sp.Matrix([
            [sp.cos(theta), -sp.sin(theta), 0, length*sp.cos(theta)],
            [sp.sin(theta),  sp.cos(theta), 0, length*sp.sin(theta)],
            [0,              0,             1, 0                  ],
            [0,              0,             0, 1                  ]
        ])

    T = sp.simplify(dh_matrix(theta1, l1) * dh_matrix(theta2, l2))
    return theta1, theta2, l1, l2, T[0, 3], T[1, 3]

# Inicializa modelo
t1_s, t2_s, l1_s, l2_s, f_x, f_y = calculo_cinematica_inversa()

# ===================== MODBUS CLIENT =====================
c = ModbusClient(
    host=ESP32_IP,
    port=MODBUS_PORT,
    unit_id=UNIT_ID,
    auto_open=True,
    auto_close=False
)

# ===================== ENVIO PARA ESP32 =====================
def enviar_para_esp32(ang1, ang2):
    """Envia ângulos em graus + trigger"""

    # Abre conexão se necessário
    if not c.is_open:
        if not c.open():
            print(f"Erro: Não conectou em {ESP32_IP}")
            return False

    # Limita valores
    ang1 = int(round(max(0, min(180, ang1))))
    ang2 = int(round(max(0, min(180, ang2))))

    print(f"Enviando -> θ1: {ang1} | θ2: {ang2}")

    # Escreve ângulos (regs 0 e 1)
    ok = c.write_multiple_registers(0, [ang1, ang2])
    if not ok:
        print("Erro ao escrever ângulos")
        return False

    # Pequeno delay pra garantir escrita
    time.sleep(0.05)

    # Dispara trigger (reg 2)
    ok = c.write_single_register(2, 1)
    if not ok:
        print("Erro ao enviar trigger")
        return False

    return True

# ===================== LOOP PRINCIPAL =====================
def principal():
    print("\n--- Controle de Robô 2R via Modbus TCP ---")

    try:
        ang1 = float(input("Ângulo θ1 (0-180°): "))
        ang2 = float(input("Ângulo θ2 (0-180°): "))

        # ===================== CINEMÁTICA DIRETA =====================
        r1 = np.radians(ang1)
        r2 = np.radians(ang2)

        x_f = f_x.subs({
            t1_s: r1,
            t2_s: r2,
            l1_s: L1_VAL,
            l2_s: L2_VAL
        })

        y_f = f_y.subs({
            t1_s: r1,
            t2_s: r2,
            l1_s: L1_VAL,
            l2_s: L2_VAL
        })

        print(f"Posição Teórica -> X: {float(x_f):.2f} | Y: {float(y_f):.2f}")

        # ===================== ENVIO =====================
        if enviar_para_esp32(ang1, ang2):
            print("✔ Dados enviados com sucesso!")
        else:
            print("✖ Falha no envio Modbus.")

    except ValueError:
        print("Entrada inválida.")

# ===================== MAIN =====================
if __name__ == "__main__":

    print("Conecte ao WiFi: ESP32_ROBOT")

    while True:
        principal()

        sair = input("Sair? (s/n): ").lower()
        if sair == 's':
            c.close()
            print("Conexão encerrada.")
            break