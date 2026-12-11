#include <iostream>
#include <fstream>

#include "ac.sdk.common.h"
#include "acs.loader.h"


//-------------------------------------------------------------------------------
//① 설       명  : 
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void servoEnable(const void* aSdkHandle, const bool& aEnabled)
{
	bool bServoEnabled;
	if (acs_getServoEnable(aSdkHandle, bServoEnabled) == AC_OK)
	{
		if (!bServoEnabled && aEnabled)
		{
			acs_setServoEnable(aSdkHandle, true);
			Sleep(1000);
		}
	}
}


//-------------------------------------------------------------------------------
//① 설       명  : 
//② 인       수  :	aCmdMode=6:CW, 7:CCW
//③ 리       턴  :
//-------------------------------------------------------------------------------
void testMove(const void* aSdkHandle, const int& aCmdMode)
{
	int iRet = acs_setMove(aSdkHandle, aCmdMode, 100, 6000, 100, 100);
	if (iRet == AC_OK)	printf("acs_setMove ok : %d, cw", aCmdMode);
	else				printf("acs_setMove : fail, %d", iRet);

	Sleep(1000);

	iRet = acs_setSlowDownStop(aSdkHandle);
	if (iRet == AC_OK)	printf("acs_setSlowDownStop ok : %d, stop slow", aCmdMode);
	else				printf("acs_setSlowDownStop : fail, %d", iRet);
}

//-------------------------------------------------------------------------------
//① 설       명  : 
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void testAbsPos(const void* aSdkHandle, const int& aAbsPos)
{
	int iRet = acs_setClearPosition(aSdkHandle);
	if (iRet == AC_OK)	printf("acs_setClearPosition ok");
	else				printf("acs_setClearPosition : fail, %d", iRet);

	iRet = acs_setMoveAbsPos(aSdkHandle, 100, 6000, 100, 100, aAbsPos);
	if (iRet == AC_OK)	printf("acs_setMoveAbsPos ok");
	else				printf("acs_setMoveAbsPos : fail, %d", iRet);

	//Sleep(100);

	//if (aAbsPos != aOverridePos)
	//{
	//	iRet = acs_setPositionOverride(aSdkHandle, aOverridePos);
	//	if (iRet == AC_OK)	printf("acs_setMoveAbsPos ok");
	//	else				printf("acs_setMoveAbsPos : fail, {}", iRet);
	//}

	Sleep(10000);
}

//-------------------------------------------------------------------------------
//① 설       명  : 
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void testIncPos(void* pSdkHandle, const int& aIncPos)
{
	int iRet = acs_setMoveIncPos(pSdkHandle, 100, 6000, 100, 100, aIncPos);
	if (iRet == AC_OK)	printf("acs_setMoveIncPos ok");
	else				printf("acs_setMoveIncPos : fail, %d", iRet);

	Sleep(5000);

	iRet = acs_setSlowDownStop(pSdkHandle);
	if (iRet == AC_OK)	printf("acs_setSlowDownStop ok : stop slow");
	else				printf("acs_setSlowDownStop : fail, %d", iRet);
}

//-------------------------------------------------------------------------------
//① 설       명  : 
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void testGet_LogicPosition(void* aSdkHandle)
{
	int pos;
	int iRet = acs_getLogicPosition(aSdkHandle, pos);
	if (iRet == AC_OK)	printf("acs_getLogicPosition ok : %d", pos);
	else				printf("acs_getLogicPosition : fail, %d", iRet);
}

//-------------------------------------------------------------------------------
//① 설       명  : 
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void testGet_RealPosition(void* aSdkHandle)
{
	int pos;
	int iRet = acs_getRealPosition(aSdkHandle, pos);
	if (iRet == AC_OK)	printf("acs_getRealPosition ok : %d", pos);
	else				printf("acs_getRealPosition : fail, %d", iRet);
}


//-------------------------------------------------------------------------------
//① 설       명  : 목표 위치에 도달했는지 체크
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void testGetInPosition(const void* aSdkHandle)
{
	bool inPos;
	acs_getInPosition(aSdkHandle, inPos);
	printf("acs_getInPosition : fail, %d", inPos);
}

//-------------------------------------------------------------------------------
//① 설       명  : 
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void testSlowStop(const void* aSdkHandle)
{
	int iRet = acs_setSlowDownStop(aSdkHandle);
	if (iRet == AC_OK)	printf("acs_setSlowDownStop ok : stop slow");
	else				printf("acs_setSlowDownStop : fail, %d", iRet);
}

//-------------------------------------------------------------------------------
//① 설       명  : 
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void testProgramPause(void* aSdkHandle)
{
	int pos = 0;
	int iRet = acs_setProgramPause(aSdkHandle);
	if (iRet == AC_OK)	printf("acs_setProgramPause ok");
	else				printf("acs_setProgramPause : fail, %d", iRet);
}

//-------------------------------------------------------------------------------
//① 설       명  : 위치 이동중 stop하지 않고 위치 재설정하기
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void testPositionOverride(void* aSdkHandle, const int& aOverridePos)
{
	int iRet = acs_setPositionOverride(aSdkHandle, aOverridePos);
	if (iRet == AC_OK)	printf("acs_setPositionOverride ok");
	else				printf("acs_setPositionOverride : fail, %d", iRet);
}

//-------------------------------------------------------------------------------
//① 설       명  : 멈추지 않고 속도 재설정하기
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void testSpeedOverride(void* aSdkHandle, const int& aOverrideSpeed)
{
	int pos;
	int iRet = acs_setSpeedOverride(aSdkHandle, aOverrideSpeed);
	if (iRet == AC_OK)	printf("acs_setSpeedOverride ok");
	else				printf("acs_setSpeedOverride : fail, %d", iRet);
}

//-------------------------------------------------------------------------------
//① 설       명  : 위치값 초기화
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void testClearPosition(void* aSdkHandle)
{
	int iRet = acs_setClearPosition(aSdkHandle);
	if (iRet == AC_OK)	printf("acs_setClearPosition ok");
	else				printf("acs_setClearPosition : fail, %d", iRet);
}

//-------------------------------------------------------------------------------
//① 설       명  : 
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void useAPI(const char* aLibPath, const char* aPlatformArch)
{
	acs_init(aLibPath, aPlatformArch, 0);	 // AiC-MT 제품의 경우 값 0

	void* deviceHandle = acs_addDevice();
	if (deviceHandle != nullptr)
	{
        // Timeout: 2000ms, asynchronous connect: false, auto reconnection: false, reconnection interval: 5000ms, reconnection count: 3
        acs_configTCP(deviceHandle, "192.168.0.5", 502, 2000, false, false, 5000, 3);
		int iRet = acs_connect(deviceHandle);
		if (iRet == AC_OK)
		{
			servoEnable(deviceHandle, true);
			// CW
			testMove(deviceHandle, 6);
			// CCW
			testMove(deviceHandle, 7);
			// AbsPos
			testAbsPos(deviceHandle, 10000);
			// IncPos
			testIncPos(deviceHandle, -5000);
			// clear position
			testClearPosition(deviceHandle);
			// testGet_LogicPosition(deviceHandle);
			// testGet_RealPosition(deviceHandle);
			testSlowStop(deviceHandle);
			acs_disconnect(deviceHandle);
		}
	}
	acs_free();
}

//-------------------------------------------------------------------------------
//① 설       명  : 
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
std::string GetExecutablePath() {
	char path[MAX_PATH] = { 0 };
	if (GetModuleFileNameA(NULL, path, MAX_PATH)) {
		return std::string(path);
	}
	return "";
}

//-------------------------------------------------------------------------------
//① 설       명  : 
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
std::string FindLibFolder(const std::string& relativePath) {
	std::string fullPath = GetExecutablePath();
	if (!fullPath.empty()) {
		for (int i = 0; i < 10; ++i) {
			size_t lastSlash = fullPath.find_last_of("\\/");
			if (lastSlash != std::string::npos) {
				fullPath = fullPath.substr(0, lastSlash);
			}
			else {
				break;
			}

			std::string libPath = fullPath + "\\" + relativePath;

			DWORD ftyp = GetFileAttributesA(libPath.c_str());
			if (ftyp != INVALID_FILE_ATTRIBUTES && (ftyp & FILE_ATTRIBUTE_DIRECTORY)) {
				return libPath;
			}
		}
	}
	return "";
}

//-------------------------------------------------------------------------------
//① 설       명  : 
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
int main()
{
	ACHandle hInst;

	std::string sdkPath = FindLibFolder("acsdk");

	const char osArch[] =
#ifdef _M_X64
		"x64";  // x64 아키텍처일 때
#elif defined(_M_IX86)
		"x86";  // x86 아키텍처일 때
#else
		"unknown";  // 알 수 없는 아키텍처
#endif

#ifdef _WIN32
	hInst = ACS_Load(sdkPath.c_str(), osArch);
#else
	std::string exePath = GetCurrentExecutablePath();
	std::string libPath = exePath.substr(0, exePath.find_last_of("/")) + "/acsdk";

	hInst = ACS_Load(libPath.c_str(), osArch);
#endif

	if (hInst == NULL)
	{
		printf("motion sdk load fail");
		return 0;
	}

	ACSDK_Info* pInfo = acs_info();
	std::cout << " >> ACSMotion Info : " << pInfo->name << ", " << pInfo->company << ", " << pInfo->builddate << std::endl;

	useAPI(sdkPath.c_str(), osArch);

	ACS_UnloadLibrary(hInst);
}