import serial
import math
import pyvjoy
import time
import serial.tools.list_ports

def find_steering_wheel_port():
    for port in serial.tools.list_ports.comports():
        try:
            ser = serial.Serial(port.device, 9600, timeout=1.5)
            time.sleep(1)
            ser.reset_input_buffer()
            
            for _ in range(5):
                line = ser.readline().decode('utf-8', errors='ignore').strip()
                if line:
                    try:
                        float(line)
                        ser.close()
                        return port.device
                    except ValueError:
                        continue
            ser.close()
        except (serial.SerialException, PermissionError):
            continue
    return None


PORT = find_steering_wheel_port()
BAUDRATE = 9600

MIN_VAL = 117.0
CENTER_VAL = 210.0
MAX_VAL = 620.0

EXPONENT_RIGHT = 0.5 
EXPONENT_LEFT = 0.85  

try:
    j = pyvjoy.VJoyDevice(1)
    ser = serial.Serial(PORT, BAUDRATE)
    print("Трансляция руля в vJoy успешно запущена! Можно сворачивать и играть.")

    while True:
        line = ser.readline().decode('utf-8', errors='ignore').strip()
        
        try:
            raw_val = float(line)
            
            if raw_val < CENTER_VAL:
                norm = (raw_val - CENTER_VAL) / (CENTER_VAL - MIN_VAL)
                norm = max(-1.0, min(0.0, norm))
                corrected = -math.pow(abs(norm), EXPONENT_LEFT)
            else:
                norm = (raw_val - CENTER_VAL) / (MAX_VAL - CENTER_VAL)
                norm = max(0.0, min(1.0, norm))
                corrected = math.pow(norm, EXPONENT_RIGHT)
            
            vjoy_position = int((corrected + 1.0) * 16384)
            vjoy_position = max(0, min(32768, vjoy_position))
            
            j.set_axis(pyvjoy.HID_USAGE_X, vjoy_position)
            
        except ValueError:
            continue

except serial.SerialException as e:
    print(f"Ошибка порта: {e}")
except pyvjoy.vJoyException as e:
    print(f"Ошибка vJoy. Проверь, установлен ли драйвер и включен ли Device #1: {e}")
except KeyboardInterrupt:
    print("\nТрансляция остановлена.")
