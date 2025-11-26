import serial
import time
import binascii

# --- 关键修改：扫描所有出现的端口 ---
PORTS_TO_SCAN = ["/dev/ttyUSB0", "/dev/ttyUSB1"]

# 常见的波特率
BAUDRATES = [115200, 19200, 38400, 57600, 9600]
# 常见的 ID
SLAVE_IDS = [9, 11, 1, 2]


def calculate_crc(data):
    """计算 Modbus RTU CRC"""
    crc = 0xFFFF
    for pos in data:
        crc ^= pos
        for i in range(8):
            if (crc & 1) != 0:
                crc >>= 1
                crc ^= 0xA001
            else:
                crc >>= 1
    return crc.to_bytes(2, byteorder='little')


def scan():
    print("🚀 开始终极扫描...\n")

    for port in PORTS_TO_SCAN:
        print(f"👉 正在检查端口: {port}")
        print("-" * 30)

        for baud in BAUDRATES:
            try:
                # 尝试打开端口
                ser = serial.Serial(port=port, baudrate=baud, timeout=0.1, write_timeout=0.1)
            except Exception as e:
                # 如果端口打不开（可能被占用了，或者是无效的），就跳过
                continue

            for slave_id in SLAVE_IDS:
                # 构建命令：读取状态 (ID + 03 + 07D0 + 0001 + CRC)
                cmd_body = bytes([slave_id, 0x03, 0x07, 0xD0, 0x00, 0x01])
                cmd = cmd_body + calculate_crc(cmd_body)

                try:
                    ser.reset_input_buffer()
                    ser.write(cmd)
                    response = ser.read(10)  # 尝试读取

                    if len(response) > 0:
                        print("\n" + "⭐" * 20)
                        print(f"🎉 找到机械爪了！！！")
                        print(f"   📍 端口 (Port): {port}")
                        print(f"   ⚡ 波特率 (Baudrate): {baud}")
                        print(f"   🆔 设备 ID (Slave ID): {slave_id}")
                        print(f"   📄 响应数据: {binascii.hexlify(response)}")
                        print("⭐" * 20 + "\n")

                        print("💡 请根据上面的结果修改你的控制脚本。")
                        ser.close()
                        return  # 找到了就直接结束
                except:
                    pass

            ser.close()
        print(f"   (端口 {port} 扫描完毕，未发现响应)\n")

    print("❌ 所有端口和波特率都试过了，还是没反应。")
    print("下一步建议：")
    print("1. 确保你刚才运行了 'sudo chmod 666 /dev/ttyUSB0 /dev/ttyUSB1'")
    print("2. 尝试拔掉 USB 线，等待 5 秒，再重新插上。")


if __name__ == "__main__":
    scan()