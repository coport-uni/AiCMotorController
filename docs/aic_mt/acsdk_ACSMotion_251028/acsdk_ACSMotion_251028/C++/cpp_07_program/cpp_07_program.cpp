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
//② 인       수  :	aStep
//③ 리       턴  :
//-------------------------------------------------------------------------------
void testProgramStep(const void* aSdkHandle, const int& aStep)
{
	int iRet = acs_setProgramStep(aSdkHandle, aStep);
	if (iRet == AC_OK)	printf("acs_setProgramStep ok : %d", aStep);
	else				printf("acs_setProgramStep : fail, %d", iRet);

	iRet = acs_setStartProgramMode(aSdkHandle);
	if (iRet == AC_OK)	printf("acs_setStartProgramMode ok");
	else				printf("acs_setStartProgramMode : fail, %d", iRet);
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

			TProgData progData;
			// ABS 명령어 설정
			progData.command = CommandType::CMD_ABS;	// ABS 명령어
			progData.info.motion = {
			5000,	 // Position
			1,	 // StartSpeedLev
			100,	 // StartSpeed
			1,	 // MaxSpeedLev
			2000,	 // MaxSpeed
			1,	 // AccelTimeLev
			500,	 // AccelTime
			1,	 // DecelTimeLev
			500,	 // DecelTime
			0,	 // SCurveEnable
			100,	 // SCurveAccDecTime
			0		 // ContinueEnable
			};

			acs_setProgramCommand(deviceHandle, 0, progData);	 // step0, ABS 명령어 입력

			progData.command = CommandType::CMD_END;  // CMD_END 명령어
			acs_setProgramCommand(deviceHandle, 1, progData);	 // step1, END 명령어 입력

			testProgramStep(deviceHandle, 0);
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