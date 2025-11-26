1. 运行super.py检查gripper连接usb接口
2. 替换
   ser = serial.Serial(port="/dev/ttyUSB0", baudrate=115200, timeout=1,
                    parity=serial.PARITY_NONE, stopbits=serial.STOPBITS_ONE, bytesize=serial.EIGHTBITS)
   中的port
3. 运行grippertest.py检测是否开合正常
4. 安装pymodus通讯库 pip3 install pygame pymodbus
5. 运行xbox_gripper_control.py
