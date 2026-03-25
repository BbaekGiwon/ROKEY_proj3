# check_meat.py
# 고기가 인분에 맞게 있는지 확인

import rclpy
import DR_init

import numpy as np


def check_meat(node=None, serv_cnt=2):
    from DSR_ROBOT2 import movel, movejx
    from rokey.proj import function as fun
    
    # --- 기준 포즈/오프셋 (단위: [mm, mm, mm, deg, deg, deg])
    CHECK_POS = [670., 100., 100., 12., 180., 12.] # 첫 번째 확인 위치

    OFFSET_Y_1 = [0,-220,0,0,0,0] # 두 번째 행동을 위한 OFFSET for 고기
    MOVE_UP_1  = [0, 0, 50, 0, 0, 0] # 상승 OFFSET

    # 세팅
    fun.setup_robot()
    fun.move_to_home()
    fun.release()
    
    # 고기 불판에 놓기
    for i in range(serv_cnt):
        # 고기 있는지 확인
        ############################################################################################
        fun.grip_meat()                                                                             # gripper 닫기
        movejx(fun.X(np.array(CHECK_POS) + np.array(MOVE_UP_1) + np.array(OFFSET_Y_1) * i))          # 고기 위치로 이동
        movejx(fun.X(np.array(CHECK_POS) + np.array(OFFSET_Y_1) * i))                                # 체크 위치로 하강
        
        if not fun.check_meat():                                                                    # 고기 있는지 확인
            print(f"NO MEAT AT {i} PLACE!!")
            fun.move_to_home()
            fun.release()
            return False
            
        movejx(fun.X(np.array(CHECK_POS) + np.array(MOVE_UP_1) + np.array(OFFSET_Y_1) * i))           # 상승
        ############################################################################################
    
    fun.move_to_home()
    fun.release()
    return True
    
        
if __name__ == "__main__":
    # for single robot
    ROBOT_ID = "dsr01"
    ROBOT_MODEL = "m0609"
    DR_init.__dsr__id = ROBOT_ID
    DR_init.__dsr__model = ROBOT_MODEL

    rclpy.init()
    node = rclpy.create_node("check_meat", namespace=ROBOT_ID)
    DR_init.__dsr__node = node

    check_meat()

    rclpy.shutdown()