# pick and place in 1 method. from pos1 to pos2 @20241104

import rclpy

# for single robot
ROBOT_ID = "dsr01"
ROBOT_MODEL = "m0609"


import DR_init

DR_init.__dsr__id = ROBOT_ID
DR_init.__dsr__model = ROBOT_MODEL


def main(args=None):
    rclpy.init(args=args)
    node = rclpy.create_node("rokey_move_periodic", namespace=ROBOT_ID)

    DR_init.__dsr__node = node

    try:
        from DSR_ROBOT2 import (
            move_periodic,
            set_tool,
            set_tcp,
            movej,
            DR_TOOL,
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
    example_amp = [0.0, 0.0, 0.0, 0.0, 0.0, 30.0]

    if rclpy.ok():
        
        print(f"Moving to joint position: {JReady}")
        movej(JReady)

        print(f"Starting move_periodic: {example_amp}")
        # period로 속도 조절
        move_periodic(amp=example_amp, period=5.0, atime=0.02, repeat=3, ref=DR_TOOL)

    rclpy.shutdown()


if __name__ == "__main__":
    main()
