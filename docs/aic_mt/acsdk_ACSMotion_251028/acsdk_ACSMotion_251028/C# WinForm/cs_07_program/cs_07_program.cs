//내용 :
//  - load
//  - device connect
//  - program start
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
    // Configure TCP: 2000 ms timeout, no async connect, no auto-reconnect,
    // 5000 ms reconnect interval, 3 reconnect attempts
    int cfg = ACSMotionSDK.acs_configTCP(
        pAxisHandle,
        "192.168.0.1",
        502,
        2000,   // connection timeout (ms)
        false,  // async connect
        false,  // auto-reconnect
        5000,   // reconnect interval (ms)
        3       // reconnect attempt count
    );
    if (cfg != acs_return.AC_OK)
    {
        Console.WriteLine($"configTCP error    : {cfg}");
        ACSMotionSDK.acs_free();
        return;
    }

    int ret = ACSMotionSDK.acs_connect(pAxisHandle);
    if (ret != acs_return.AC_OK)
    {
        Console.WriteLine($"connect error      : {ret}");
        ACSMotionSDK.acs_free();
        return;
    }
}

int result = ACSMotionSDK.acs_setProgramStep(pAxisHandle, 0);

result = ACSMotionSDK.acs_setStartProgramMode(pAxisHandle);

//-------------------------------------------------------------------------------
//① 설       명  : 통신 연결 해제
//② 인       수  :
//③ 리       턴  :
//-------------------------------------------------------------------------------
ACSMotionSDK.acs_disconnect(pAxisHandle);
ACSMotionSDK.acs_free();