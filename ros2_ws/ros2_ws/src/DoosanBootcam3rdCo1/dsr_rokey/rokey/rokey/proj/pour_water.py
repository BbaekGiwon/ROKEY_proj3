# pour_water.py
# 인원 수에 맞게 물을 따라준다

import rclpy
from rclpy.node import Node
import DR_init

import numpy as np


def pour_water(node=None, people_cnt=4):
    from DSR_ROBOT2 import movel, movej, get_current_posj
    from rokey.proj import function as fun

    # --- 기준 포즈/오프셋 (단위: [mm, mm, mm, deg, deg, deg])
    BOTTLE_POS = [899., -96., 115., 0., 97., -89.] # 물병 위치
    MID_POS = [870., -24., 310., 0.9, 89., -85.]   # 따르기전 위치 초기화
    DES_POS = [[870., 105., 160., 0.9, 89., -85.], # 컵 위치
                [870., -153., 160., 0.9, 89., -85.],
                [870., 105., 160., 0.9, 89., -85.],
                [870., -153., 160., 0.9, 89., -85.]]
    OFFSET_X = [[0,0,0,0,0,0],      # 1,2번 째 컵 위치
                [-200,0,0,0,0,0]]   # 3,4번 째 컵 위치
    OFFSET_J6 = [0,0,0,0,0,-100] # 1번 컵에 물 따를때 6축 회전 정도 (J 좌표계임)
    OFFSET_FORCE = [0,0,10,0,0,0] # 힘제어를 위해 z 축으로 조금 띄우기
    MOVE_UP  = [0, 0, 150, 0, 0, 0] # 상승 OFFSET

    fun.setup_robot()
    fun.move_to_home()
    fun.release()

    # 물병 잡기
    ############################################################################################
    movel(fun.X(np.array(BOTTLE_POS) + np.array(MOVE_UP)), vel=100)                # 병 위치로 이동
    movel(fun.X(np.array(BOTTLE_POS)), vel=100)                                     # 하강
    fun.grip_bottle()                                                            # 병 잡기
    movel(fun.X(np.array(BOTTLE_POS) + np.array(MOVE_UP)), vel=100)                  #상승
    ############################################################################################
    
    # 물 따르기
    for i in range(people_cnt):
        # 위치 초기화 -> 중앙으로
        movel(fun.X(np.array(MID_POS) + np.array(OFFSET_X[i//2])), vel=100)

        # 물 따르러 가기
        ############################################################################################
        movel(fun.X(np.array(DES_POS[i]) + np.array(MOVE_UP)) + np.array(OFFSET_X[i//2]), vel=100)           # 위치로 집근
        movel(fun.X(np.array(DES_POS[i]) + np.array(OFFSET_X[i//2])), vel=100)                               # 하강
        pos = get_current_posj()
        movej(fun.J(np.array(pos) + np.array(OFFSET_J6) * ((-1)**i)), vel=100)   # 물 따르기, 짝수면 반대로 따라야 한다.
        movej(fun.J(np.array(pos)), vel=100)                                     # 물병 원위치
        movel(fun.X(np.array(DES_POS[i]) + np.array(MOVE_UP) + np.array(OFFSET_X[i//2])), vel=100)                  # 상승
        ############################################################################################
    
    # 물병 놓기
    ############################################################################################
    movel(fun.X(np.array(BOTTLE_POS) + np.array(MOVE_UP)), vel=100)                # 병 위치로 이동
    movel(fun.X(np.array(BOTTLE_POS) + np.array(OFFSET_FORCE)), vel=100)               # 하강
    fun.force_control()                                                     # 물병 조심히 놓기
    fun.release()                                                            # 병 놓기
    movel(fun.X(np.array(BOTTLE_POS) + np.array(MOVE_UP)), vel=100)                  # 상승
    fun.move_to_home()                                                     # 홈으로 이동
    ############################################################################################
        
        
if __name__ == "__main__":
    # for single robot
    ROBOT_ID = "dsr01"
    ROBOT_MODEL = "m0609"
    DR_init.__dsr__id = ROBOT_ID
    DR_init.__dsr__model = ROBOT_MODEL

    rclpy.init()
    node = rclpy.create_node("pour_water", namespace=ROBOT_ID)
    DR_init.__dsr__node = node

    pour_water()

    rclpy.shutdown()