import rcu  # Основная библиотека для управления роботом.
import motor # Библиотека для управления моторами.
import move # Библиотека для работы с колёсной базой робота.
import servo # Библиотека для работы с сервоприводами
import sensor # Библиотека для работы с различными датчиками.
import ai # Библиотека для работы с камерой.
import trace # Библиотека для управления модулем линии.

LeftMotor1 = 1
LeftMotor2 = 2
RightMotor1 = 3
RightMotor2 = 4

Lamp = 3
v = 85
speedNow = v
SonarLeft = 1
SonarRight = 4

black = 50
center = 90    
curAngle = 90
max = 140
min = 40
kSteeringRaito = 5       
itogAngle = 90
lastSensorLeft = 0
lastSensorRight = 0

def sgn(num):
    # Функция возвращает 1, если num положительное, -1, если отрицательное, или оставляет 0
    if(num > 0): return 1
    elif (num < 0): return -1
    else: return 0

def Drive(v): 
    motor.SetMotor(LeftMotor1, v)
    motor.SetMotor(LeftMotor2, v)
    motor.SetMotor(RightMotor1, v)
    motor.SetMotor(RightMotor2, v)

def EMERGENCY_STOP():
    motor.SetMotor(LeftMotor1, 0)
    motor.SetMotor(LeftMotor2, 0)
    motor.SetMotor(RightMotor1, 0)
    motor.SetMotor(RightMotor2, 0)
    rcu.SetWaitForTime(0.001)

def RullCalibr():
    rcu.SetServo(2, 90)

def FilterSensor():
    global sensorLeft, sensorRight, lastSensorLeft, lastSensorRight
    sensorLeft = sensor.GetLaserDist(1, 1) / 10
    if(sensorLeft > 250 or sensorLeft < 5):
        sensorLeft = lastSensorLeft
    lastSensorLeft = sensorLeft
    
    sensorRight = sensor.GetLaserDist(4, 1) / 10
    if(sensorRight > 250 or sensorRight < 5):
        sensorRight = lastSensorRight
    lastSensorRight = sensorRight

def MovementWall():
    global itogAngle,curAngle

    # FilterSensor()
    error = (sensor.GetLaserDist(1, 1) / 10 - sensor.GetLaserDist(4, 1) / 10)
    # rcu.SetDisplayString(10, "l = " + str(lastSensorLeft) + "           ", 0xFFE0, 0x0000)
    # rcu.SetDisplayString(11, "r = " + str(lastSensorRight) + "          ", 0xFFE0, 0x0000)   
    if (abs(error) >= 900):
        angleFromSensors = center + sgn(error) * center  // 10
    else:
        angleFromSensors = center + error / 2
    # rcu.SetDisplayString(12, "err = " + str(error) + "          ", 0xFFE0, 0x0000)      
    # rcu.SetDisplayString(13, "ang = " + str(angleFromSensors) + "          ", 0xFFE0, 0x0000)      

    curAngle = curAngle + sgn(angleFromSensors - curAngle) // 10
    curAngle = angleFromSensors
    if curAngle > max:
        curAngle = max
    elif curAngle < min:
        curAngle = min
    rcu.SetDisplayString(4, "abs = " + str(abs(curAngle - itogAngle)) + "  ", 0xFFE0, 0x0000)
    rcu.SetDisplayString(6, "cur = " + str(curAngle) + "  ", 0xFFE0, 0x0000)
    rcu.SetDisplayString(8, "itog = " + str(itogAngle) + "  ", 0xFFE0, 0x0000)
    rcu.SetDisplayString(5, "error = " + str(error) + "  ", 0xFFE0, 0x0000)

    if abs(curAngle - itogAngle) > 5: # было 5 
        itogAngle = curAngle 
    
    rcu.SetServo(2,itogAngle)


def get_pressed_buttons(value):
    buttons = []
    for i in range(20): 
        mask = 1 << i # Степень двойки (битовая маска)
        if value & mask:
            buttons.append(i)
    return buttons

def task1():
    global v
    cross = 0
    RullCalibr()
    rcu.SetWaitForTime(2)
    rcu.SetSysTime()
    while rcu.GetSysTime()  < 10165:
        MovementWall()
        error = (sensor.GetLaserDist(1, 1) / 10 - sensor.GetLaserDist(4, 1) / 10)
        if error >= -1111 and error < -200 or error >= -40 and error < -15:
            v = 45
        elif error < 1111  and error > 200 or error <= 40 and error > 15:
            v = 45
        else:
            v = speedNow
        Drive(v)  
        buttons = get_pressed_buttons(rcu.GetBTModuleRemoteCode()) 
        if 1 in buttons: # если кнопка 2 в массиве
            v = 0
            Drive(v)
    
    Drive(0)

    # for i in range(1):
    #     rcu.SetDisplayString(1, "value = " + str(trace.GetTraceV2I2C(3, 5)), 0xFFE0, 0x0000)
    #     if trace.GetTraceV2I2C(3, 5) < black: # если заметил перекресток
    #         v = 30
    #         rcu.SetLCDClear(0x0F0F) # сделай экран зеленым
    #         cross += 1 # добавь к cross += 1
    #         rcu.SetSysTime() # сбрось таймер
    #         while trace.GetTraceV2I2C(3, 5) < black: # пока видишь перекресток
    #             MovementWall(v) # рули
    #             drive(v) # едь задними колесами
    #         if rcu.GetSysTime() // 10 < 0.2: # если перекресток короткий
    #             rcu.SetSysTime() # снова сбрось таймер
    #             while rcu.GetSysTime() < 1000:
    #                 MovementWall(v) # рули
    #                 drive(v) # едь задними колесами   
    #             if rcu.GetSysTime() // 10 > 0.9 and not trace.GetTraceV2I2C(3, 5) < black: # если не встретил второй перекресток.
    #                 MovementWall(v) # рули
    #                 drive(v) # едь задними колесами
    #             else: # иначе если встретил
    #                 v = 60
    #                 while trace.GetTraceV2I2C(3, 5) < black: # пока видишь перекресток
    #                     MovementWall(v) # рули
    #                     drive(v) # едь задними колесами       
    #         else:
    #             EMERGENCY_STOP()
            
    #     else:
    #         rcu.SetLCDClear(0x0000)
     #   rcu.SetDisplayString(1, "LeftSonar = " + str(sensor.GetLaserDist(SonarLeft, 1) // 10) + "   ", 0xFFE0, 0x0000)
    #    rcu.SetDisplayString(3, "RightSonar = " + str(sensor.GetLaserDist(SonarRight, 1) // 10) + "   ", 0xFFE0, 0x0000)

task1()