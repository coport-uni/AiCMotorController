//내용 :
//  - load
//  - device connect
//  - read parameter
//  - write parameter
//  - device disconnect
//  - free

using ACSMotion_API_Loader;
using System.Collections.Generic;
using System.Runtime.InteropServices;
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
// 축 추가 & TCP 설정 & 연결
IntPtr pAxisHandle = (IntPtr)ACSMotionSDK.acs_addDevice();
if (pAxisHandle == IntPtr.Zero)
{
    Console.WriteLine("Failed to add device");
    return;
}

// timeout: 2000 ms, asyncConnect: false,
// autoReconnect: false, reconnectInterval: 5000 ms, retryCount: 3
int cfgRet = ACSMotionSDK.acs_configTCP(
    pAxisHandle,
    "192.168.0.1",
    502,
    2000,
    false,
    false,
    5000,
    3
);
if (cfgRet != acs_return.AC_OK)
{
    Console.WriteLine($"configTCP error: {cfgRet}");
    ACSMotionSDK.acs_free();
    return;
}

int connRet = ACSMotionSDK.acs_connect(pAxisHandle);
if (connRet != acs_return.AC_OK)
{
    Console.WriteLine($"Connect error : {connRet}");
    ACSMotionSDK.acs_free();
    return;
}

// --- ReadParameter 테스트 ---
IntPtr ptrReadJson;
int readRet = ACSMotionSDK.acs_ReadParamter(
    pAxisHandle,
    "Operation Control Group",
    "Servo On/Off",
    out ptrReadJson
);

if (readRet == acs_return.AC_OK && ptrReadJson != IntPtr.Zero)
{
    string readJson = Marshal.PtrToStringAnsi(ptrReadJson) ?? "";
    Console.WriteLine("ReadParameter JSON:");
    Console.WriteLine(readJson);
}
else
{
    Console.WriteLine($"ReadParameter failed: {readRet}");
}

// --- WriteParameter 테스트 ---
IntPtr ptrWriteJson;
int writeRet = ACSMotionSDK.acs_WriteParamter(
    pAxisHandle,
    "Operation Control Group",
    "Servo On/Off",
    1,                  // 쓰기할 값
    out ptrWriteJson
);

if (writeRet == acs_return.AC_OK && ptrWriteJson != IntPtr.Zero)
{
    string writeJson = Marshal.PtrToStringAnsi(ptrWriteJson) ?? "";
    Console.WriteLine("WriteParameter JSON:");
    Console.WriteLine(writeJson);
}
else
{
    Console.WriteLine($"WriteParameter failed: {writeRet}");
}

//-------------------------------------------------------------------------------
//① 설       명  : 통신 연결 해제
//② 인       수  :
//③ 리       턴  :
//-------------------------------------------------------------------------------
ACSMotionSDK.acs_disconnect(pAxisHandle);
ACSMotionSDK.acs_free();