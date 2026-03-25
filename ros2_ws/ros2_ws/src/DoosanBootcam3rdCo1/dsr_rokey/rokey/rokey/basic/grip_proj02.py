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
            move_periodic,
            DR_TOOL,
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
    # --- 조인트 준비자세
    JReady = posj([0, 0, 90, 0, 90, 0])
    print(f"Moving to joint position: {JReady}")
    movej(JReady)
    # --- 기준 포즈/오프셋 (단위: [mm, mm, mm, deg, deg, deg])
    BASE_POS = [[402., 254., 41., 125., 180., 125.,],
                [298., 246., 39., 134., 180., 133.],
                [353., 158., 43., 136., 180., 135.]]
    DES_POS = [[345., -21., 37., 135., -180., 135.],
               [403., -106., 47., 101., -180., 100.],
               [297., -115., 40., 138., -178., 138.]]
    BASE_LAST_POS = [351., 220., 39., 3., 180., 1.5]
    DES_LAST_POS = [348., -80., 44., 132., -177., 132.]
    
    MOVE_UP  = [0, 0, 150, 0, 0, 0]
    MOVE_UP_CAL = [0, 0, 50, 0, 0, 0]

    release()
    time.sleep(0.5)

    for i in range(3):
        ############################################################################################
        # 집기
        movel(X(np.array(BASE_POS[i]) + np.array(MOVE_UP)))
        movel(X(np.array(BASE_POS[i])))
        grip()
        time.sleep(0.5)
    
        movel(X(np.array(BASE_POS[i]) + np.array(MOVE_UP)))
        ############################################################################################
        ############################################################################################
        # 놓기
        movel(X(np.array(DES_POS[i]) + np.array(MOVE_UP)))
        movel(X(np.array(DES_POS[i]) + np.array(MOVE_UP_CAL)))
        task_compliance_ctrl(stx=[500, 500, 500, 100, 100, 100])
        time.sleep(0.5)
        print("Starting set_desired_force")
        set_desired_force(fd=[0, 0, -20, 0, 0, 0], dir=[0, 0, 1, 0, 0, 0], mod=DR_FC_MOD_REL)
        # 외력이 0 이상 5 이하이면 0
        # 외력이 5 초과이면 -1
        while not check_force_condition(DR_AXIS_Z, max=5):
            print("Waiting for an external force greater than 5 ")
            time.sleep(0.5)
            pass
        release()
        time.sleep(0.5)
        release_force()
        time.sleep(0.5)
        release_compliance_ctrl()
        time.sleep(0.5)
        movel(X(np.array(DES_POS[i]) + np.array(MOVE_UP)))
        ############################################################################################
    
    # 마지막 집기
    movel(X(np.array(BASE_LAST_POS) + np.array(MOVE_UP)))
    movel(X(np.array(BASE_LAST_POS)))
    grip()
    time.sleep(0.5)
    movel(X(np.array(BASE_LAST_POS) + np.array(MOVE_UP)))

    # 마지막 놓기
    movel(X(np.array(DES_LAST_POS) + np.array(MOVE_UP)))
    movel(X(np.array(DES_LAST_POS) + np.array(MOVE_UP_CAL)))

    task_compliance_ctrl(stx=[500, 500, 500, 100, 100, 100])
    time.sleep(0.5)
    print("Starting set_desired_force")
    set_desired_force(fd=[0, 0, -20, 0, 0, 0], dir=[0, 0, 1, 0, 0, 0], mod=DR_FC_MOD_REL)
    # 외력이 0 이상 5 이하이면 0
    # 외력이 5 초과이면 -1
    while not check_force_condition(DR_AXIS_Z, max=10):
        print("Waiting for an external force greater than 5 ")
        time.sleep(0.5)
        pass
    amp = [0.0, 0.0, 0.0, 0.0, 0.0, 10.0]
    amove_periodic(amp=amp, period=3.0, atime=0.02, repeat=3, ref=DR_TOOL)
    time.sleep(1)
    while True:
        cal_pos, _ = get_current_posx()
        if cal_pos[2] <= 40:
            release()
            time.sleep(0.5)
            break
    
    release_force()
    time.sleep(0.5)
    release_compliance_ctrl()
    time.sleep(0.5)
    movel(X(np.array(DES_LAST_POS) + np.array(MOVE_UP)))        

    rclpy.shutdown()
if __name__ == "__main__":
    main()