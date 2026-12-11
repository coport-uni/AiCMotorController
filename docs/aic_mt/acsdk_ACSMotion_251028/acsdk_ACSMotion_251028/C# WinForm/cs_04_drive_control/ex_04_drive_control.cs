//내용 :
//  - load
//  - device connect
//  - servo enable
//  - cw, stop, ccw, stop, abs, inc
//  - device disconnect
//  - free

using ACSMotion_API_Loader;
using System.Collections.Generic;
using System.Text;


//-------------------------------------------------------------------------------
//① 설       명  : SDK 초기화
//② 인       수  :
//③ 리       턴  :
//-------------------------------------------------------------------------------
ACSMotionSDK.acs_init("../../../acsdk", "x64", 0); //AiC-MT Series 제품 식별 코드 0

//-------------------------------------------------------------------------------
//① 설       명  : 통신 연결
//② 인       수  :
//③ 리       턴  :
//-------------------------------------------------------------------------------
IntPtr pAxisHandle = (IntPtr)ACSMotionSDK.acs_addDevice();

if (pAxisHandle != IntPtr.Zero)
{
    // timeout 2000 ms, asyncConnect = false, autoReconnection = false,
    // reconnectionInterval = 5000 ms, reconnectionCount = 3
    int ret = ACSMotionSDK.acs_configTCP(
        pAxisHandle,
        "192.168.0.1",
        502,
        2000,
        false,
        false,
        5000,
        3
    );
    if (ret != acs_return.AC_OK)
    {
        Console.WriteLine($"configTCP error    : {ret}");
        ACSMotionSDK.acs_free();
        return;
    }

    ret = ACSMotionSDK.acs_connect(pAxisHandle);
    if (ret != acs_return.AC_OK)
    {
        Console.WriteLine($"connect error      : {ret}");
        ACSMotionSDK.acs_free();
        return;
    }
}

// Servo‐enable check and (if necessary) turn‐on
bool bServoEnabled;
if (ACSMotionSDK.acs_getServoEnable(pAxisHandle, out bServoEnabled) == acs_return.AC_OK)
{
    if (!bServoEnabled)
    {
        // enable the servo
        ACSMotionSDK.acs_setServoEnable(pAxisHandle, true);
        Thread.Sleep(2000);
    }
}

int pos = 0;
int result = 0;
//CW
result = ACSMotionSDK.acs_setMove(pAxisHandle, 6, 100, 6000, 100, 100);
result = ACSMotionSDK.acs_setSlowDownStop(pAxisHandle);
result = ACSMotionSDK.acs_getLogicPosition(pAxisHandle, ref pos);
result = ACSMotionSDK.acs_getRealPosition(pAxisHandle, ref pos);

//CCW
result = ACSMotionSDK.acs_setMove(pAxisHandle, 7, 100, 6000, 100, 100);
result = ACSMotionSDK.acs_setSlowDownStop(pAxisHandle);
result = ACSMotionSDK.acs_getLogicPosition(pAxisHandle, ref pos);
result = ACSMotionSDK.acs_getRealPosition(pAxisHandle, ref pos);

//AbsPos
result = ACSMotionSDK.acs_setClearPosition(pAxisHandle);
result = ACSMotionSDK.acs_setMoveAbsPos(pAxisHandle, 100, 6000, 100, 100, 1000);
int iLogicSpeed = 0;
int iRealSpeed = 0;
result = ACSMotionSDK.acs_getLogicSpeed(pAxisHandle, ref iLogicSpeed);
result = ACSMotionSDK.acs_getRealSpeed(pAxisHandle, ref iRealSpeed);
Thread.Sleep(2000);
result = ACSMotionSDK.acs_getLogicPosition(pAxisHandle, ref pos);
result = ACSMotionSDK.acs_getRealPosition(pAxisHandle, ref pos);

//IncPos
result = ACSMotionSDK.acs_setClearPosition(pAxisHandle);
result = ACSMotionSDK.acs_setMoveIncPos(pAxisHandle, 100, 6000, 100, 100, 1000);
result = ACSMotionSDK.acs_getLogicSpeed(pAxisHandle, ref iLogicSpeed);
result = ACSMotionSDK.acs_getRealSpeed(pAxisHandle, ref iRealSpeed);

result = ACSMotionSDK.acs_setPositionOverride(pAxisHandle, 2000);
result = ACSMotionSDK.acs_setSpeedOverride(pAxisHandle, 200);

Thread.Sleep(2000);
result = ACSMotionSDK.acs_getLogicPosition(pAxisHandle, ref pos);
result = ACSMotionSDK.acs_getRealPosition(pAxisHandle, ref pos);


//-------------------------------------------------------------------------------
//① 설       명  : 통신 연결 해제
//② 인       수  :
//③ 리       턴  :
//-------------------------------------------------------------------------------
ACSMotionSDK.acs_disconnect(pAxisHandle);
ACSMotionSDK.acs_free();