#include <iostream>
#include <fstream>

#include "ac.sdk.common.h"
#include "acs.loader.h"


//-------------------------------------------------------------------------------
//① 설       명  : 
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void useAPI(const char *aLibPath, const char *aPlatformArch) 
{
    // 1) 라이브러리 초기화
    int rc = acs_init(aLibPath, aPlatformArch, 0); // AiC-MT 제품의 경우 값 0
    if (rc != AC_OK)
    {
        std::printf("acs_init failed: %d\n", rc);
        return;
    }

    // 2) 디바이스 핸들 생성
    void *deviceHandle = acs_addDevice();
    if (!deviceHandle)
    {
        std::puts("acs_addDevice returned nullptr");
        acs_free();
        return;
    }

    // 3) TCP 설정 & 연결
    // Timeout: 2000ms, asynchronous connect: false, auto reconnection: false, reconnection interval: 5000ms, reconnection count: 3
    acs_configTCP(deviceHandle, "192.168.0.5", 502, 2000, false, false, 5000, 3);
    rc = acs_connect(deviceHandle);
    if (rc != AC_OK)
    {
        std::printf("acs_connect failed: %d\n", rc);
        acs_free();
        return;
    }

    // ──────────────── getVersion ────────────────
    const char *driver = nullptr;
    const char *controller = nullptr;
    const char *modelName = nullptr;
    rc = acs_getVersion(deviceHandle, &driver, &controller, &modelName);
    if (rc == AC_OK)
    {
        std::printf("acs_getVersion ok : %s, %s, %s\n", driver, controller, modelName);
    }
    else
    {
        std::printf("acs_getVersion fail : %d\n", rc);
    }

    // 4) 정리
    acs_disconnect(deviceHandle);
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