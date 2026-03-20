from machine import Pin, SoftI2C
import framebuf
import time

class OLED_1inch5(framebuf.FrameBuffer):
    def __init__(self, addr, i2c):
        self.width = 128
        self.height = 128
        self.addr = addr
        self.i2c = i2c
        self.buffer = bytearray(self.height * self.width // 8)
        super().__init__(self.buffer, self.width, self.height, framebuf.MONO_VLSB)
        self.init_display()

    def write_cmd(self, cmd):
        self.i2c.writeto(self.addr, bytearray([0x00, cmd]))

    def write_data(self, buf):
        self.i2c.writeto(self.addr, b'\x40' + buf)

    def init_display(self):
        """Послідовність ініціалізації дисплея SH1107"""
        self.write_cmd(0xAE) # Display off
        self.write_cmd(0x00) # Set lower column address
        self.write_cmd(0x10) # Set higher column address
        self.write_cmd(0xB0) # Set page address
        self.write_cmd(0xDC) # Set display start line
        self.write_cmd(0x00)
        self.write_cmd(0x81) # Set contrast control
        self.write_cmd(0x60) # Contrast value
        self.write_cmd(0x20) # Set memory addressing mode
        self.write_cmd(0xA1) # Set segment re-map
        self.write_cmd(0xC0) # Set COM output scan direction
        self.write_cmd(0xA8) # Set multiplex ratio
        self.write_cmd(0x7F)
        self.write_cmd(0xD3) # Set display offset
        self.write_cmd(0x00)
        self.write_cmd(0xD5) # Set display clock divide ratio/oscillator frequency
        self.write_cmd(0x51)
        self.write_cmd(0xD9) # Set pre-charge period
        self.write_cmd(0x22)
        self.write_cmd(0xDB) # Set VCOMH deselect level
        self.write_cmd(0x35)
        self.write_cmd(0xA4) # Set entire display on/off
        self.write_cmd(0xA6) # Set normal/inverse display
        self.fill(0)
        self.show()
        self.write_cmd(0xAF) # Display on

    def show(self):
        """Копіює буфер кадрів у пам'ять дисплея"""
        for page in range(16):
            self.write_cmd(0xB0 + page)
            self.write_cmd(0x00)
            self.write_cmd(0x10)
            self.write_data(self.buffer[page * 128 : (page + 1) * 128])

    def text(self, string, x, y, color=1):
        """Метод для виводу тексту (може відрізнятися в різних версіях бібліотеки)"""
        super().text(string, x, y, color)