import serial
import time
import sys
import pygame

# --- GLOBAL CONFIGURATION ---
# Gripper Slave ID (Default is 0x09)
SLAVE_ID = 0x09
# Modbus Control Register Start Address (1000)
START_ADDRESS = 0x03E8

# --- HARDCODED COMMANDS (for Activation and Status Request) ---
# Activation Request: 09 10 03 E8 00 03 06 00 00 00 00 00 00 73 30
gripper_activation = b"\x09\x10\x03\xE8\x00\x03\x06\x00\x00\x00\x00\x00\x00\x73\x30"
# Status Request: 09 03 07 D0 00 01 85 CF
gripper_status_request = b"\x09\x03\x07\xD0\x00\x01\x85\xCF"

# Initialize Serial Connection (Using the verified port /dev/ttyUSB1)
ser = serial.Serial(port="/dev/ttyUSB1", baudrate=115200, timeout=0.1,
                    parity=serial.PARITY_NONE, stopbits=serial.STOPBITS_ONE, bytesize=serial.EIGHTBITS)


# ----------------------------------------------------------------------
## Modbus RTU CRC-16 Checksum Function
# ----------------------------------------------------------------------

def calculate_modbus_crc(data: bytes) -> bytes:
    """Calculates the Modbus RTU CRC-16 checksum."""
    crc = 0xFFFF
    for pos in data:
        crc ^= pos
        for i in range(8):
            if (crc & 1) != 0:
                crc >>= 1
                crc ^= 0xA001
            else:
                crc >>= 1
    # Modbus RTU uses LSB (Little Endian) format
    return crc.to_bytes(2, byteorder='little')


# ----------------------------------------------------------------------
## Dynamic Modbus RTU Frame Generation
# ----------------------------------------------------------------------

def build_position_command(position_value: int, speed: int, force: int) -> bytes:
    """
    Dynamically constructs the Modbus RTU command frame based on position, speed, and force.
    position_value: 0 (Open) to 255 (Closed)
    """

    # Core data body (excluding CRC)
    data_body = bytes([
        SLAVE_ID, 0x10,  # 1. ID 09, Function 10 (Write Multiple Registers)
        (START_ADDRESS >> 8) & 0xFF, START_ADDRESS & 0xFF,  # 2. Start Address 03 E8
        0x00, 0x03, 0x06,  # 3. Register Count 00 03, Byte Count 06
        0x09, 0x00,  # 4. Register 1: 09 00 (Activate and Execute - rACT/rGTO)
        0x00, position_value,  # 5. Register 2: Target Position (rPOS)
        speed, force  # 6. Register 3: Speed and Force (rSPE/rFOR)
    ])

    # Calculate CRC
    crc_value = calculate_modbus_crc(data_body)

    # Modbus RTU Frame = Data Body + CRC
    return data_body + crc_value


# ----------------------------------------------------------------------
## Gripper Operation Functions
# ----------------------------------------------------------------------

def activate_gripper():
    """Sends the activation command to the gripper."""
    ser.write(gripper_activation)
    ser.read(10)  # Read the response (for flushing buffer)
    time.sleep(1)  # Wait for the gripper to initialize


def control_gripper_linear(position: float):
    """
    Controls the gripper position using a float (0.0 to 1.0).
    0.0 -> Fully Open, 1.0 -> Fully Closed
    """
    target_pos_int = int(position * 255)
    speed_int = 0xFF  # Max Speed
    force_int = 0xFF  # Max Force

    command = build_position_command(target_pos_int, speed_int, force_int)
    ser.write(command)


def joystick_linear_control():
    # --- Pygame Initialization ---
    pygame.init()
    pygame.joystick.init()

    if pygame.joystick.get_count() == 0:
        print("No joystick detected! Please ensure the controller is connected.")
        sys.exit(1)

    joystick = pygame.joystick.Joystick(0)
    joystick.init()
    print(f"\nJoystick Connected: {joystick.get_name()}")

    # Activate Gripper
    print("\n--- Activating Gripper ---")
    activate_gripper()
    print("--- Gripper Activated, Waiting for Input ---")

    running = True
    while running:
        pygame.event.pump()  # Update joystick state

        try:
            if joystick.get_numaxes() > 5:
                # Axis 5 is typically the Right Trigger (RT) on Xbox/PS4 controllers
                right_trigger_val = joystick.get_axis(5)

                # Normalize the trigger value from [-1.0, 1.0] to [0.0, 1.0]
                # 0.0 means not pressed, 1.0 means fully pressed
                normalized_val = (right_trigger_val + 1) / 2.0

                if normalized_val > 0.05:  # Ignore accidental slight movement
                    # Map the trigger value directly to the gripper position
                    # 0.0 (open) to 1.0 (closed)
                    position_target_0_to_1 = normalized_val
                    control_gripper_linear(position_target_0_to_1)

            # --- Additional Control: Quick Close/Open Buttons ---
            if joystick.get_button(0):  # Button 0 (A/X)
                print(">> Quick Open...")
                control_gripper_linear(0.0)

            if joystick.get_button(1):  # Button 1 (B/Circle)
                print(">> Quick Close...")
                control_gripper_linear(1.0)

        except IndexError:
            print("Warning: Incorrect axis count or index, exiting.")
            running = False

        time.sleep(0.01)


if __name__ == "__main__":
    try:
        joystick_linear_control()
    except KeyboardInterrupt:
        print("\nProgram terminated by user.")
    finally:
        if 'ser' in locals() and ser.is_open:
            ser.close()
            print("Serial port closed.")
        pygame.quit()