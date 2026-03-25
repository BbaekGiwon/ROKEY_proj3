# place_cup.py
# 인원수에 맞게 컵을 손님 앞에 놓는다.
# 컵 개수는 미리 인원수에 맞게 세팅해두자.

import time
import rclpy
import DR_init
import numpy as np

def place_cup(node=None, people_cnt=4):
    from DSR_ROBOT2 import movel, movesj, get_current_posj
    from rokey.proj import function as fun

    # --- 기준 포즈/오프셋 (단위: [mm, mm, mm, deg, deg, deg])
    CUP_POS = [904., 79., 114., 178.2, -135., -90.] # 컵 쌓여 있는 위치
    DES_POS = [[870, 240., 82., 7., 137., 86.],     # 컵 놓는 위치
                [870., -240., 78., 0.5, 137., 78.],
                [665., 240., 82., 7, 137., 86.],
                [665., -240., 78., 0.5, 137., 78.]]
    MOVE_SJ = [[-2.1, 46.1, 19.2, -10.9, 62.6, 268.4], # 두 번째 컵은 물병과 부딪히므로 회피 움직임
               [-14.8, 51.9, 19.5, -7.1, 69.7, 101.7]]
    OFFSET_Z = [0,0,-10,0,0,0] # 다음 컵 집을 때 좀 더 아래로 내려가기
    MOVE_UP  = [0, 0, 150, 0, 0, 0] # 상승 OFFSET

    # 초기 세팅
    fun.setup_robot()
    fun.release()
    fun.move_to_home()
    
    for i in range(people_cnt):
        # 위치 초기화
        movel(fun.X(np.array(CUP_POS) + np.array(MOVE_UP)), vel=100)

        # 컵 가지러 가기
        ############################################################################################
        movel(fun.X(np.array(CUP_POS) + np.array(OFFSET_Z) * (i + 4 - people_cnt)), vel=100)                 # 하강
        fun.grip_cup()                                                                              # 집기
        movel(fun.X(np.array(CUP_POS) + np.array(MOVE_UP)), vel=100)                                         # 상승
        ############################################################################################

        # 2번 컵 물병 피하기
        ############################################################################################
        if i == 1:
            pos = get_current_posj()
            sj_list = [fun.J(pos), fun.J(MOVE_SJ[0]), fun.J(MOVE_SJ[1])]
            movesj(sj_list, time=5) # 컵을 잡고 회전시켜서 물병 피하기
            # movejx(fun.X(np.array(DES_POS[i]) + np.array(MOVE_UP)))             # 수평 이동    
        ############################################################################################

        # 목적지로 이동
        ############################################################################################
        movel(fun.X(np.array(DES_POS[i]) + np.array(MOVE_UP)), vel=100)             # 수평 이동
        movel(fun.X(np.array(DES_POS[i])), vel=100)                                 # 하강
        fun.release()                                                      # 놓기
        movel(fun.X(np.array(DES_POS[i]) + np.array(MOVE_UP)), vel=100)              # 상승
        ############################################################################################

    fun.move_to_home()
        

if __name__ == "__main__":
    # for single robot
    ROBOT_ID = "dsr01"
    ROBOT_MODEL = "m0609"
    DR_init.__dsr__id = ROBOT_ID
    DR_init.__dsr__model = ROBOT_MODEL

    rclpy.init()
    node = rclpy.create_node("rokey_grip_simple", namespace=ROBOT_ID)
    DR_init.__dsr__node = node    

    place_cup()

    rclpy.shutdown()