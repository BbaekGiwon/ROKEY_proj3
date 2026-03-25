# place_meat.py
# 고기를 인분에 맞게 불판에 놓기

import rclpy
import DR_init

import numpy as np


def place_meat(node=None, serv_cnt=2):
    from DSR_ROBOT2 import movel, movec, DR_MV_ORI_FIXED
    from rokey.proj import function as fun
    
    # --- 기준 포즈/오프셋 (단위: [mm, mm, mm, deg, deg, deg])
    MEAT_POS = [629., 100., 48., 8., 127., 7.] # 첫 번째 고기 위치
    CHECK_POS = [670., 100., 100., 12., 180., 12.] # 첫 번째 확인 위치
    DES_POS = [419., 86., 185., 16., -180., 12.59] # 불판 위치
    DES_C_POS = [[283., 86., 104., 60., -180., 56.4], [260., 86., 0., 34.7, 180., 31.]] # 고기 내려놓는 움직임

    OFFSET_Y_1 = [0,-220,0,0,0,0] # 두 번째 행동을 위한 OFFSET for 고기
    OFFSET_Y_2 = [0,-190,0,0,0,0] # 두 번째 행동을 위한 OFFSET for 불판
    MOVE_UP_1  = [0, 0, 200, 0, 0, 0] # 상승 OFFSET
    MOVE_UP_2  = [0, 0, 50, 0, 0, 0] # movec용 상승 OFFSET

    # 세팅
    fun.setup_robot()
    fun.move_to_home()
    fun.release()
    
    # 고기 불판에 놓기
    for i in range(serv_cnt):
        # 고기 잡기
        ############################################################################################
        fun.move_to_home()                                                                      # 위치 초기화
        movel(fun.X(np.array(MEAT_POS) + np.array(OFFSET_Y_1) * i), vel=100)                               # 고기 위치로 이동
        # movel(fun.X(np.array(MEAT_POS) + np.array(OFFSET_Y_1) * i))                               # 고기 위치로 이동
        fun.grip_meat()                                                                         # 고기 잡기
        movel(fun.X(np.array(MEAT_POS) + np.array(MOVE_UP_1) + np.array(OFFSET_Y_1) * i), vel=100)         # 상승
        ############################################################################################

        # 고기 놓기
        ############################################################################################
        movel(fun.X(np.array(DES_POS) + np.array(MOVE_UP_2) + np.array(OFFSET_Y_2) * i), vel=100)          # 불판 위치로 이동
        movel(fun.X(np.array(DES_POS) + np.array(OFFSET_Y_2) * i), vel=100)                                # 하강
        movec(fun.X(np.array(DES_C_POS[0]) + np.array(OFFSET_Y_2) * i),
                  fun.X(np.array(DES_C_POS[1]) + np.array(OFFSET_Y_2) * i), angle=75)             # 고기 내려놓기
        fun.release()                                                                           # 고기 놓기
        ############################################################################################

    fun.move_to_home()
    
        
if __name__ == "__main__":
    # for single robot
    ROBOT_ID = "dsr01"
    ROBOT_MODEL = "m0609"
    DR_init.__dsr__id = ROBOT_ID
    DR_init.__dsr__model = ROBOT_MODEL

    rclpy.init()
    node = rclpy.create_node("place_meat", namespace=ROBOT_ID)
    DR_init.__dsr__node = node

    place_meat()

    rclpy.shutdown()