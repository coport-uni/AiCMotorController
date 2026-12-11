//내용 :
//  - load
//  - device connect
//  - read alarm satus
//  - read pin, digital 1/2/3 input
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
IntPtr pAxisHandle = ACSMotionSDK.acs_addDevice();
if (pAxisHandle != IntPtr.Zero)
{
    // Configure TCP: 2000 ms timeout, async connect = false, auto-reconnect = false,
    // reconnection interval = 5000 ms, reconnection attempts = 3
    ACSMotionSDK.acs_configTCP(
        pAxisHandle,
        "192.168.0.1",
        502,
        2000,    // connection timeout in ms
        false,   // async connect
        false,   // auto-reconnect
        5000,    // reconnect interval in ms
        3        // reconnect attempt count
    );

    int ret = ACSMotionSDK.acs_connect(pAxisHandle);
    if (ret != acs_return.AC_OK)
    {
        Console.WriteLine($"connect error      : {ret}");
        ACSMotionSDK.acs_free();
        return;
    }
}

int alarmH = 0; 
int alarmL = 0;
int result = ACSMotionSDK.acs_getDriveAlarmStatus(pAxisHandle, ref alarmH, ref alarmL);

int status = 0;
result = ACSMotionSDK.acs_getPinInput(pAxisHandle, ref status);
result = ACSMotionSDK.acs_getDigitalInput(pAxisHandle, 1, ref status);
result = ACSMotionSDK.acs_getDigitalInput(pAxisHandle, 2, ref status);
result = ACSMotionSDK.acs_getDigitalInput(pAxisHandle, 3, ref status);

//-------------------------------------------------------------------------------
//① 설       명  : 통신 연결 해제
//② 인       수  :
//③ 리       턴  :
//-------------------------------------------------------------------------------
ACSMotionSDK.acs_disconnect(pAxisHandle);
ACSMotionSDK.acs_free();