# Init Pose @ Jx1
# pick and place in 1 method. from pos1 to pos2 @20241104
import time
import rclpy
import DR_init
import numpy as np
from std_msgs.msg import Float64MultiArray
from rclpy.node import Node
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
            movel,
            set_tool,
            set_tcp,
            set_robot_mode,
            get_robot_mode,
            ROBOT_MODE_AUTONOMOUS,
            ROBOT_MODE_MANUAL,
            get_current_posj,
            set_velx,
            set_accx,
            set_velj,
            set_accj,
            release_compliance_ctrl,
            release_force,
            check_force_condition,
            task_compliance_ctrl,
            set_desired_force,
            DR_FC_MOD_REL,
            DR_AXIS_Z,
            get_current_posx,
            amove_periodic,
            DR_TOOL,
            posb,
            DR_LINE,
            DR_CIRCLE,
            moveb,
            DR_MV_MOD_ABS,
            DR_BASE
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
        set_tool("Tool Weight_0808")
        set_tcp("GripperDA_v1")
        set_velx(60)
        set_accx(60)
        set_velj(10)
        set_accj(10)
    # 오토 모드 진입
    set_auto_mode()
    # --- 헬퍼: numpy 배열/리스트 어떤 것이든 posx가 원하는 리스트로 바꿔줌
    def X(vec):
        # vec가 np.ndarray든 list든 tuple이든 모두 리스트로 변환
        return posx(list(vec))
    
    
    
    # release()
    # time.sleep(0.5)
    
    # --- 조인트 준비자세
    JReady = posj([0, 0, 90, 0, 90, 0])
    print(f"Moving to joint position: {JReady}")
    movej(JReady)
    # --- 기준 포즈/오프셋 (단위: [mm, mm, mm, deg, deg, deg])
    
    BASE_POS = [[556.8, -35, 10., 132.6, -179.3, 132.6],
                [556.8, 24.6, 10., 128.7, -179.3, 128.5],
                [556.8, 88.9, 10., 142.3, -179.4, 141.7]]
    TILT_POS = [[553., -35., 11.5, 174.8, -159.4, 174.7],
                [551.1, 25.2, 10.9, 1.3, 159., 0.9],
                [550.4, 88.2, 16.2, 8.9, 155., 9.7]]
    DES_POS = [[683.3, -36.5, 10., 141.3, -179.1, 141.],
               [668.4, 9.3, 10., 129.9, -178.5, 129.9],
               [670., 89.2, 10., 151.6, -179.1, 151.1]]
    MOVE_UP  = [0, 0, 150, 0, 0, 0]
    MOVE_UP_CAL = [0, 0, 10, 0, 0, 0]
    
    OFFSET_X = [50, 0, 0, 0, 0, 0]
    OFFSET_Y = [0, -50, 0, 0, 0, 0]

    

        # CASE 1) ABSOLUTE
    Jx1 = posj(45,0,90,0,90,45)
    #초기 Joint위치
    X0 = posx(370, 420, 650, 0, 180, 0) #초기 Task위치
    # Absolute Goal Poses
    X1 = posx(370, 670, 650, 0, 180, 0)
    X1a = posx(370, 670, 400, 0, 180, 0)
    X1a2= posx(370, 545, 400, 0, 180, 0)
    X1b = posx(370, 595, 400, 0, 180, 0)
    X1b2= posx(370, 670, 400, 0, 180, 0)
    X1c = posx(370, 420, 150, 0, 180, 0)
    X1c2= posx(370, 545, 150, 0, 180, 0)
    X1d = posx(370, 670, 275, 0, 180, 0)
    X1d2= posx(370, 795, 150, 0, 180, 0)
    seg11 = posb(DR_LINE, X1, radius=20)
    seg12 = posb(DR_CIRCLE, X1a, X1a2, radius=20)
    seg14 = posb(DR_LINE, X1b2, radius=20)
    seg15 = posb(DR_CIRCLE, X1c, X1c2, radius=20)
    seg16 = posb(DR_CIRCLE, X1d, X1d2, radius=20)
    b_list1 = [seg11, seg12, seg14, seg15, seg16]
    # 마지막경유점(seg16)의 blending radius는 무시됨
    movej(Jx1, vel=30, acc=60, mod=DR_MV_MOD_ABS)
    # 초기각도(Jx1)로 Joint모션
    movel(X0, vel=150, acc=250, ref=DR_BASE, mod=DR_MV_MOD_ABS)
    #초기위치(X0)로 line모션
    moveb(b_list1, vel=150, acc=250, ref=DR_BASE, mod=DR_MV_MOD_ABS)
    # 현재위치에서 시작하여 seg11(LINE), seg12(CIRCLE), seg14(LINE),
    # seg15(CIRCLE), seg16(CIRCLE)으로 이루어진 궤적을 속도 150(mm/sec)를
    # 유지하며(가감속구간 제외) 움직임 (최종point는 X1d2). 각 segment의 끝점
    # (X1, X1a2, X1b2, X1c2, X1d2)에서 20mm 거리에 도달하면 다음 segment로
    rclpy.shutdown()
if __name__ == "__main__":
    main()