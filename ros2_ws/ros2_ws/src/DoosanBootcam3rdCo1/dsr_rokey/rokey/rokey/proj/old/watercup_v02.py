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
   
    ## 조인트 준비자세
    JReady = posj([0, 0, 90, 0, 90, 0])
    print(f"Moving to joint position: {JReady}")
    movej(JReady)
    # release()                                                      
    time.sleep(0.5)
   
    # --- 기준 포즈/오프셋 (단위: [mm, mm, mm, deg, deg, deg])
    CUP_POS = [904., 79., 114., 178.2, -135., -90.]
    DES_POS = [[876, 240., 82., 7., 137., 86.],
                [857., -240., 78., 0.5, 138., 78.],
                [665., 241., 82., 7, 137., 86.],
                [656., -240., 78., 0.5, 139., 78.]]
    OFFSET_Z = [0,0,-10,0,0,0] # 컵 위치 보정
    
    MOVE_UP  = [0, 0, 150, 0, 0, 0]
    FORCE_OFFSET = [0, 0, 20, 0, 0, 0] # 힘제어 위치를 고려해서 조금 더 위로 가기
    
    cup_cnt = 4 # 1~4
    
    for i in range(cup_cnt):
        # 위치 초기화
        movel(X(np.array(CUP_POS) + np.array(MOVE_UP)))

        # 컵 가지러 가기
        ############################################################################################
        movel(X(np.array(CUP_POS) + np.array(OFFSET_Z) * i))             # 하강
        grip()                                                            # 집기
        time.sleep(2)
        movel(X(np.array(CUP_POS) + np.array(MOVE_UP)))                  # 상승
        ############################################################################################

        # 목적지로 이동
        ############################################################################################
        movel(X(np.array(DES_POS[i]) + np.array(MOVE_UP)))             # 수평 이동
        movel(X(np.array(DES_POS[i])))
        
        # 컵 내려놓기
        release()                                                      # 놓기
        time.sleep(0.5)
        
        movel(X(np.array(DES_POS[i]) + np.array(MOVE_UP)))                   # 상승
        ############################################################################################

    # 물 따르기
    for i in range(cup_cnt):
        # 위치 초기화
        movel(X(np.array(CUP_POS) + np.array(MOVE_UP)))

        # 컵 가지러 가기
        ############################################################################################
        movel(X(np.array(CUP_POS) + np.array(OFFSET_Z) * i))             # 하강
        grip()                                                            # 집기
        time.sleep(2)
        movel(X(np.array(CUP_POS) + np.array(MOVE_UP)))                  # 상승
        ############################################################################################

        # 물 따르러 이동
        ############################################################################################
        movel(X(np.array(DES_POS[i]) + np.array(FORCE_OFFSET)))          # 수평 이동
        task_compliance_ctrl(stx=[500, 500, 500, 100, 100, 100])         # 힘제어 시작
        time.sleep(0.5)
        
        release_force()                                                  # 힘제어 해제
        time.sleep(0.5)
        
    rclpy.shutdown()
if __name__ == "__main__":
    main()