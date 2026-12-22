import bluetooth

class Ble:
    NAME = "CAM-DW201-이대영"
    UART = bluetooth.UUID("6E400001-B5A3-F393-E0A9-E50E24DCCA9E")
    TX = (bluetooth.UUID("6E400003-B5A3-F393-E0A9-E50E24DCCA9E"), bluetooth.FLAG_NOTIFY)
    RX = (bluetooth.UUID("6E400002-B5A3-F393-E0A9-E50E24DCCA9E"), bluetooth.FLAG_WRITE | bluetooth.FLAG_WRITE_NO_RESPONSE)
    SERVICE = (UART, (TX, RX))

    def __init__(self):
        self.ble = bluetooth.BLE()
        self.conn = None
        self.command = ""
        
    def deinit(self):
        self.ble.gap_advertise(None)
        self.ble.active(False)
        
    def set_bluetooth(self):
        self.ble.active(True)
        self.ble.irq(self.ble_irq)
        ((self.tx_handle, self.rx_handle),) = self.ble.gatts_register_services((self.SERVICE,))

    def make_payload(self, name):
        n = name.encode()
        return bytes([2, 0x01, 0x06]) + bytes([len(n) + 1, 0x09]) + n

    def advertise(self):
        self.ble.gap_advertise(100_000, adv_data=self.make_payload(self.NAME))
        print("광고중:", self.NAME)
    
    def ble_irq(self, event, data):
        if event == 1:                             
            self.conn = data[0]
            print("연결")
        elif event == 2:                            
            self.conn = None
            print("끊김")
            self.advertise()
        elif event == 3:                            
            self.command = self.ble.gatts_read(self.rx_handle).decode().strip()
            
    def send(self, msg):
        print(msg)
        if self.conn is not None:
            self.ble.gatts_notify(self.conn, self.tx_handle, msg.encode())
            
