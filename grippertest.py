import serial
import time
import binascii
import sys

"""
Activation  request: 09 10 03 E8 00 03 06 00 00 00 00 00 00 73 30
Closing the Gripper: 09 10 03 E8 00 03 06 09 00 00 FF FF FF 42 29
Opening the Gripper: 09 10 03 E8 00 03 06 09 00 00 00 FF FF 72 19
"""
print("This script is for testing robotiq 2 finger gripper")
ser = serial.Serial(port="/dev/ttyUSB1", baudrate=115200, timeout=1,
                    parity=serial.PARITY_NONE, stopbits=serial.STOPBITS_ONE, bytesize=serial.EIGHTBITS)
gripper_activation = b"\x09\x10\x03\xE8\x00\x03\x06\x00\x00\x00\x00\x00\x00\x73\x30"
gripper_status_request =b"\x09\x03\x07\xD0\x00\x01\x85\xCF"
gripper_close = b"\x09\x10\x03\xE8\x00\x03\x06\x09\x00\x00\xFF\xFF\xFF\x42\x29"
gripper_open = b"\x09\x10\x03\xE8\x00\x03\x06\x09\x00\x00\x00\xFF\xFF\x72\x19"


def open_gripper():
    ser.write(gripper_activation)
    time.sleep(0.01)
    ser.write(gripper_status_request)
    time.sleep(1)
    ser.write(gripper_open)


def close_gripper():
    ser.write(gripper_activation)
    time.sleep(0.01)
    ser.write(gripper_status_request)
    time.sleep(1)
    ser.write(gripper_close)


def open_and_close_demo():
    counter = 0
    while counter < 1:
        counter = counter + 1
        ser.write(gripper_activation)
        data_raw = ser.readline()
        print(data_raw)
        data = binascii.hexlify(data_raw)
        print("Response 1 ", data)
        time.sleep(0.01)
        ser.write(gripper_status_request)
        data_raw = ser.readline()
        print(data_raw)
        data = binascii.hexlify(data_raw)
        print("Response 2 ", data)
        time.sleep(1)

    while True:
        print("Close gripper")
        ser.write(gripper_close)
        data_raw = ser.readline()
        print(data_raw)
        data = binascii.hexlify(data_raw)
        print("Response 3 ", data)
        time.sleep(2)
        print("Open gripper")
        ser.write(gripper_open)
        data_raw = ser.readline()
        print(data_raw)
        data = binascii.hexlify(data_raw)
        print("Response 4 ", data)
        time.sleep(2)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        open_and_close_demo()