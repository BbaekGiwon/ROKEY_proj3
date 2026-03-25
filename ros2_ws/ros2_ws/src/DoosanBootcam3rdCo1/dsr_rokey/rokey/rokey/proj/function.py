# function.py

import time
from DSR_ROBOT2 import (
    set_digital_output, get_digital_input, movej, movel, set_tool, set_tcp,
    set_robot_mode, get_robot_mode, ROBOT_MODE_AUTONOMOUS, ROBOT_MODE_MANUAL,
    get_current_posj, set_velx, set_accx, set_velj, set_accj,
    release_compliance_ctrl, release_force, check_force_condition,
    task_compliance_ctrl, set_desired_force, DR_FC_MOD_REL, DR_AXIS_Z, get_current_posx
)
from DR_common2 import posx, posj

ON, OFF = 1, 0

# 홈위치로 이동
def move_to_home():
    ## 조인트 준비자세
    JReady = posj([0, 0, 90, 0, 90, 0])
    print(f"Moving to joint position: {JReady}")
    movej(JReady, vel=100)

# set_digital_output 이후 신호 수신
def wait_digital_input(sig_num):
    while not get_digital_input(sig_num):
        time.sleep(0.5)
        print(f"Wait for digital input: {sig_num}")

# gripper 놓기 -> 90mm, 40N
def release():
    print("digital 0 1 0 (release)")
    set_digital_output(2, ON)
    set_digital_output(1, OFF)
    set_digital_output(3, OFF)
    wait_digital_input(2)
    time.sleep(0.5)

# 컵 잡기 -> 90mm, 5N
def grip_cup():
    print("digital 1 0 (grip cup)")
    set_digital_output(1, ON)
    set_digital_output(2, OFF)
    wait_digital_input(1)
    time.sleep(1.8)

# 병 잡기 -> 90mm, 15N
def grip_bottle():
    print("digital 1 0 (grip bottle)")
    set_digital_output(3, ON)
    set_digital_output(2, OFF)
    wait_digital_input(3)
    time.sleep(1.8)

# 고기 잡기 -> 90mm, 15N
def grip_meat():
    print("digital 1 0 (grip meat)")
    set_digital_output(3, ON)
    set_digital_output(2, OFF)
    wait_digital_input(3)
    time.sleep(1.8)

# 소금&후추 잡기 -> 90mm, 15N
def grip_salt_n_pepper():
    print("digital 1 0 (grip salt)")
    set_digital_output(3, ON)
    set_digital_output(2, OFF)
    wait_digital_input(3)
    time.sleep(1.8)

# Z축 힘제어 -> force: -30N, check: 5N
def force_control():
    print("force control start")
    task_compliance_ctrl(stx=[500, 500, 500, 100, 100, 100])
    time.sleep(0.5)
    set_desired_force(fd=[0, 0, -30, 0, 0, 0], dir=[0, 0, 1, 0, 0, 0], mod=DR_FC_MOD_REL)
    while not check_force_condition(DR_AXIS_Z, max=5):
        print("Waiting for an external force greater than 5 ")
        time.sleep(0.5)
        pass
    release_force()
    time.sleep(0.5)
    release_compliance_ctrl()
    time.sleep(0.5)

# Z축 힘제어로 소금&후추 통 있는지 확인
def check_salt_n_pepper():
    checked = True # 통이 있는지 여부

    # 힘제어
    print("force control start")
    task_compliance_ctrl(stx=[500, 500, 500, 100, 100, 100])
    time.sleep(0.5)
    set_desired_force(fd=[0, 0, -30, 0, 0, 0], dir=[0, 0, 1, 0, 0, 0], mod=DR_FC_MOD_REL)
    while not check_force_condition(DR_AXIS_Z, max=10):
        pos, _ = get_current_posx()
        if pos[2] < 55: # 통 위치 아래로 내려가면 없다고 판단
            checked = False
            break
        print("Waiting for an external force greater than 10 ")
        time.sleep(0.5)
        pass
    release_force()
    time.sleep(0.5)
    release_compliance_ctrl()
    time.sleep(0.5)

    return checked

# Z축 힘제어로 고기 있는지 확인
def check_meat():
    checked = True # 고기 있는지 여부

    # 힘제어
    print("force control start")
    task_compliance_ctrl(stx=[500, 500, 500, 100, 100, 100])
    time.sleep(0.5)
    set_desired_force(fd=[0, 0, -30, 0, 0, 0], dir=[0, 0, 1, 0, 0, 0], mod=DR_FC_MOD_REL)
    while not check_force_condition(DR_AXIS_Z, max=5):
        pos, _ = get_current_posx()
        if pos[2] < 55: # 고기 위치 아래로 내려가면 없다고 판단
            checked = False
            break
        print("Waiting for an external force greater than 10 ")
        time.sleep(0.5)
        pass
    release_force()
    time.sleep(0.5)
    release_compliance_ctrl()
    time.sleep(0.5)

    return checked



# 현재 버전에서 ROBOT_MODE 변경이 안 되는 버그가 존재
# 우회 방법: 로봇을 한번 움직인 후에 모드 전환 시도

# manual mode 설정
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

# auto mode 설정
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

# mode setup
def setup_robot():
    """
    작업 시작하기 전에 1번만 호출하면 됨
    (Tool/TCP/속도 및 자동모드 전환)
    """
    if set_manual_mode():
        set_tool("Tool Weight_0808")
        set_tcp("GripperDA_v1")
        set_velx(60)
        set_accx(60)
        set_velj(10)
        set_accj(10)

    ok = set_auto_mode()
    print("AUTO MODE:", ok)

# --- 헬퍼: numpy 배열/리스트 어떤 것이든 posx가 원하는 리스트로 바꿔줌
# movel 용
def X(vec):
    # vec가 np.ndarray든 list든 tuple이든 모두 리스트로 변환
    return posx(list(vec))
# movej 용
def J(vec):
    # vec가 np.ndarray든 list든 tuple이든 모두 리스트로 변환
    return posj(list(vec))