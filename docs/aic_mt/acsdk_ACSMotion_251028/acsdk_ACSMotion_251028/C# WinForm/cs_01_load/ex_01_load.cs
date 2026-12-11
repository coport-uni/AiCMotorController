//내용 :
//  - SDK 정보 가져오기
//  - load
//  - free


using ACSMotion_API_Loader;

//-------------------------------------------------------------------------------
// description : 
// argument    : 
// return      : 
//-------------------------------------------------------------------------------
ACSDK_Info info = ACSMotionSDK.GetACSDKInfo();
Console.WriteLine(" Name        : " + info.name);
Console.WriteLine(" Description : " + info.description);
Console.WriteLine(" Company     : " + info.company);
Console.WriteLine(" Build       : " + info.builddate);

//-------------------------------------------------------------------------------
// description : 
// argument    : 
// return      : 
//-------------------------------------------------------------------------------
ACSMotionSDK.acs_init("../../../acsdk", "x64", 0); //AiC-MT Series 제품 식별 코드 0
ACSMotionSDK.acs_free();
