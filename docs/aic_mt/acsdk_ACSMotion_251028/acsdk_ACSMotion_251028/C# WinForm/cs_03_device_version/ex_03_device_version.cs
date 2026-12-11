//내용 :
//  - load
//  - device connect
//  - device version 정보 가져오기
//  - device disconnect
//  - free

using ACSMotion_API_Loader;
using System.Runtime.InteropServices;
using System.Text;


//-------------------------------------------------------------------------------
// description : SDK 초기화
// argument    : 
// return      : 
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
    // e.g. timeout 2000ms, asyncConnect false, autoReconnection false, reconnection interval 5000ms, reconnection count 3
    ACSMotionSDK.acs_configTCP(
        pAxisHandle,
        "192.168.0.1",
        502,
        2000,
        false,
        false,
        5000,
        3
    );

    int ret = ACSMotionSDK.acs_connect(pAxisHandle);
    if (ret != acs_return.AC_OK)
    {
        Console.WriteLine($"connect error      : {ret}");
        ACSMotionSDK.acs_free();
        return;
    }
}

//-------------------------------------------------------------------------------
//① 설       명  : 디바이스 정보 가져오기
//② 인       수  :
//③ 리       턴  :
//-------------------------------------------------------------------------------
IntPtr pDriver, pController, pModel;

// acs_getVersion 함수 호출
int rc = ACSMotionSDK.acs_getVersion(pAxisHandle, out pDriver, out pController, out pModel);
if (rc == acs_return.AC_OK)
{
    string drv = Marshal.PtrToStringAnsi(pDriver);
    string ctrl = Marshal.PtrToStringAnsi(pController);
    string mdl = Marshal.PtrToStringAnsi(pModel);
    Console.WriteLine($"Driver     : {drv}");
    Console.WriteLine($"Controller : {ctrl}");
    Console.WriteLine($"Model      : {mdl}");
}
else
{
    Console.WriteLine($"acs_getVersion failed: {rc}");
}

//-------------------------------------------------------------------------------
//① 설       명  : 통신 연결 해제
//② 인       수  :
//③ 리       턴  :
//-------------------------------------------------------------------------------
ACSMotionSDK.acs_disconnect(pAxisHandle);
ACSMotionSDK.acs_free();