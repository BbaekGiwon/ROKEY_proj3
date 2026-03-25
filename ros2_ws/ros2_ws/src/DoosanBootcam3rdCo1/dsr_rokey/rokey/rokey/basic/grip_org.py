# pick and place in 1 method. from pos1 to pos2 @20241104
import time
import rclpy
import DR_init

# for single robot
ROBOT_ID = "dsr01"
ROBOT_MODEL = "m0609"

DR_init.__dsr__id = ROBOT_ID
DR_init.__dsr__model = ROBOT_MODEL

ON, OFF = 1, 0

def main(args=None):
    rclpy.init(args=args)
    node = rclpy.create_node("rokey_grip_simple", namespace=ROBOT_ID)

    DR_init.__dsr__node = node

    try:
        from DSR_ROBOT2 import (
            set_digital_output,
            get_digital_input,
            movej,
            set_tool,
            set_tcp,
            set_robot_mode,
            get_robot_mode,
            ROBOT_MODE_AUTONOMOUS,
            ROBOT_MODE_MANUAL,
            get_current_posj,
            get_tool,
            set_velx,
            set_accx,
            set_velj,
            set_accj,

        )

        from DR_common2 import posx, posj

    except ImportError as e:
        print(f"Error importing DSR_ROBOT2 : {e}")
        return

    def wait_digital_input(sig_num):
        while not get_digital_input(sig_num):
            time.sleep(0.5)
            print(f"Wait for digital input: {sig_num}")
            pass

    def release():
        print("set for digital output 0 1 for release")
        set_digital_output(2, ON)
        set_digital_output(1, OFF)
        wait_digital_input(2)

    def grip():
        print("set for digital output 1 0 for grip")
        set_digital_output(1, ON)
        set_digital_output(2, OFF)
        wait_digital_input(1)

    # 현재 버전에서 ROBOT_MODE 변경이 안 되는 버그가 존재
    # 우회 방법: 로봇을 한번 움직인 후에 모드 전환 시도
    def set_manual_mode():
        # 현재 위치로 movej 명령을 실행
        Jtemp = get_current_posj()
        movej(Jtemp, vel=5, acc=5)

        # 로봇 모드를 ROBOT_MODE_MANUAL로 변경 시도
        set_robot_mode(ROBOT_MODE_MANUAL)

        # 모드 변경이 실제로 적용되었는지 확인
        if get_robot_mode() != ROBOT_MODE_MANUAL:
            print("Manual Mode Change Failed!!!!")
            return False
        else:
            # 성공 시 True 반환
            return True

    def set_auto_mode():
        # 현재 위치로 movej 명령을 실행
        Jtemp = get_current_posj()
        movej(Jtemp, vel=5, acc=5)

        # 로봇 모드를 ROBOT_MODE_AUTONOMOUS로 변경 시도
        set_robot_mode(ROBOT_MODE_AUTONOMOUS)

        # 모드 변경이 실제로 적용되었는지 확인
        if get_robot_mode() != ROBOT_MODE_AUTONOMOUS:
            print("Auto Mode Change Failed!!!!")
            return False
        else:
            # 성공 시 True 반환
            return True


    # 매뉴얼 모드 진입 시도
    if set_manual_mode():  
        # 매뉴얼 모드 진입시 로봇 설정 수행
        set_tool("Tool Weight")
        set_tcp("GripperDA_v1")
        set_velx(30)
        set_accx(30)
        set_velj(10)
        set_accj(10)
    
    # 오토 모드 진입
    set_auto_mode()

    JReady = posj([0, 0, 90, 0, 90, 0])
    
    print(f"Moving to joint position: {JReady}")
    movej(JReady)

    while rclpy.ok():
        grip()
        time.sleep(0.5)
        
        release()
        time.sleep(0.5)

    rclpy.shutdown()


if __name__ == "__main__":
    main()
