from machine import Pin, ADC, SoftI2C, Timer
from OLED_1inch5 import OLED_1inch5
from time import sleep

# --- Налаштування дисплею ---
i2c_num = 1
sda_pin = Pin(6)
scl_pin = Pin(7)
WIDTH = 128
HEIGHT = 128
OLED_ADDR = 0x3d

i2c = SoftI2C(scl=scl_pin, sda=sda_pin, freq=1_000_000)
OLED = OLED_1inch5(OLED_ADDR, i2c)

# --- Налаштування датчиків та кнопок ---
photoresistor = ADC(Pin(26))
potentiometer = ADC(Pin(27)) # Потенціометр на сусідній пін
button = Pin(3, Pin.IN, Pin.PULL_UP)

# Глобальні змінні
display_on = True
light_val = 0
pot_val = 0

# --- П.9: Переривання для кнопки ---
def toggle_display(pin):
    global display_on
    # Невелика затримка для захисту від брязкоту контактів
    sleep(0.05)
    if pin.value() == 0:
        display_on = not display_on
        if not display_on:
            OLED.fill(0)
            OLED.show()

button.irq(trigger=Pin.IRQ_FALLING, handler=toggle_display)

# --- П.10: Переривання по таймеру ---
def update_data(timer):
    global light_val, pot_val
    # Зчитуємо дані (П.6 та П.11)
    light_val = photoresistor.read_u16() / 65535 * 100
    pot_val = potentiometer.read_u16() / 65535 * 100

# Таймер спрацьовує кожні 200 мс
t = Timer(-1)
t.init(period=200, mode=Timer.PERIODIC, callback=update_data)

# --- Головний цикл оновлення екрану ---
while True:
    print("Button state:", button.value())
    if display_on:
        OLED.fill(0)
        
        # Фоторезистор (П.8)
        OLED.text("Light: {:.1f}%".format(light_val), 5, 5, 15)
        w_light = int(light_val * 120 / 100)
        OLED.rect(0, 20, 127, 20, 15) # Рамка
        OLED.rect(2, 22, w_light, 16, 1, ) # Заповнення
        
        # Потенціометр (П.11)
        OLED.text("Pot: {:.1f}%".format(pot_val), 5, 50, 15)
        w_pot = int(pot_val * 120 / 100)
        OLED.rect(0, 65, 127, 20, 15)
        OLED.rect(2, 67, w_pot, 16, 1, )
        
        OLED.show()
    
    sleep(0.1)