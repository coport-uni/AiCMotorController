//내용 :
//  - SDK 정보 가져오기
//  - load
//  - device search : 같은 네트워크에 있는 디바이스 검색
//  - free


using ACSMotion_API_Loader;
using System.Runtime.InteropServices;


//-------------------------------------------------------------------------------
// description : 
// argument    : 
// return      : 
//-------------------------------------------------------------------------------
static int OnMsgResult(string aJsonMsg)
{
    Console.WriteLine(aJsonMsg);
    return acs_return.AC_OK;
}

//-------------------------------------------------------------------------------
// description : 
// argument    : 
// return      : 
//-------------------------------------------------------------------------------
DoOnMsgResult _callbackResult = new DoOnMsgResult(OnMsgResult);
IntPtr _onCallback = Marshal.GetFunctionPointerForDelegate(_callbackResult);


//-------------------------------------------------------------------------------
// description : 
// argument    : 
// return      : 
//-------------------------------------------------------------------------------
int ret = ACSMotionSDK.acs_init("../../../acsdk", "x64", 0); //AiC-MT Series 제품 식별 코드 0
if (ret == acs_return.AC_OK)
{
    ACSMotionSDK.acs_searchDevice(_callbackResult);
}

ACSMotionSDK.acs_free();
