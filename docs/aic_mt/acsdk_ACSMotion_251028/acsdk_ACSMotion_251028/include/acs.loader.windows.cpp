#pragma hdrstop
#define _ACS_LOADER_C_

#include <stdio.h>
#include <string>
#include <stdexcept>

#include "acs.loader.windows.h"

#ifdef __cplusplus
extern "C"
{
#endif

typedef struct {
	const char*		name;
	FARPROC*		ptr;
}LIB_FUNCT;

HINSTANCE ACS_Load(const char* libPath, const char* arch)
{
	//std::string path = libPath;
	std::string path = std::string(libPath) + "\\ACSMotion_" + std::string(arch) + ".dll";
	return ACS_LoadLibrary(path.c_str());
}

HINSTANCE ACS_LoadLibrary(const char* lpLibFileName)
{
	try
	{
		HINSTANCE hLibrary = NULL;		
		if ((hLibrary = LoadLibrary(lpLibFileName)) == NULL)
		{
			int errCode = GetLastError();
			return NULL;
		}

		LIB_FUNCT func[] = {
			{"acs_info",					(FARPROC*)&acs_info},

			{"acs_init",					(FARPROC*)&acs_init},
			{"acs_free",					(FARPROC*)&acs_free},

			{"acs_addDevice",				(FARPROC*)&acs_addDevice},
			{"acs_deleteDevice",			(FARPROC*)&acs_deleteDevice},
			{"acs_ClearDevice",				(FARPROC*)&acs_ClearDevice},
            {"acs_configProtocol",			(FARPROC*)&acs_configProtocol},
			{"acs_configTCP",				(FARPROC*)&acs_configTCP},

			{"acs_connect",					(FARPROC*)&acs_connect},
			{"acs_disconnect",				(FARPROC*)&acs_disconnect},

			{"acs_ConnectAll",				(FARPROC*)&acs_ConnectAll},
			{"acs_DisconnectAll",			(FARPROC*)&acs_DisconnectAll},

			{"acs_searchDevice",			(FARPROC*)&acs_searchDevice},
			{"acs_setLogConfig",			(FARPROC*)&acs_setLogConfig},
			{"acs_setLogLevel",				(FARPROC*)&acs_setLogLevel},
			
			{"acs_getConnectStatus",		(FARPROC*)&acs_getConnectStatus},
			{"acs_getVersion",				(FARPROC*)&acs_getVersion},
			{"acs_setSaveAllParamters",		(FARPROC*)&acs_setSaveAllParamters},
			{"acs_setServoEnable",			(FARPROC*)&acs_setServoEnable},
			{"acs_getServoEnable",			(FARPROC*)&acs_getServoEnable},
			{"acs_setReset",				(FARPROC*)&acs_setReset},
			{"acs_setAlarmReset",			(FARPROC*)&acs_setAlarmReset},
			{"acs_getAlarmType",			(FARPROC*)&acs_getAlarmType},
			
			{"acs_setProgramStep",			(FARPROC*)&acs_setProgramStep},
			{"acs_setStartProgramMode",		(FARPROC*)&acs_setStartProgramMode},
			{"acs_setStartIndexMode",		(FARPROC*)&acs_setStartIndexMode},
			{"acs_setProgramPause",			(FARPROC*)&acs_setProgramPause},
			{"acs_setSlowDownStop",			(FARPROC*)&acs_setSlowDownStop},
			{"acs_setEmergencyStop",		(FARPROC*)&acs_setEmergencyStop},
			{"acs_setHomeSearchMethod",		(FARPROC*)&acs_setHomeSearchMethod},
			{"acs_setStartHomeSearch",		(FARPROC*)&acs_setStartHomeSearch},
			{"acs_setPositionOverride",		(FARPROC*)&acs_setPositionOverride},
			{"acs_setSpeedOverride",		(FARPROC*)&acs_setSpeedOverride},
			{"acs_setMoveAbsPos",			(FARPROC*)&acs_setMoveAbsPos},
			{"acs_setMoveIncPos",			(FARPROC*)&acs_setMoveIncPos},
			{"acs_setMove",					(FARPROC*)&acs_setMove},

			{"acs_getInPosition",			(FARPROC*)&acs_getInPosition},
			{"acs_getLogicPosition",		(FARPROC*)&acs_getLogicPosition},
			{"acs_getRealPosition",			(FARPROC*)&acs_getRealPosition},

			{"acs_setClearLogicPosition",	(FARPROC*)&acs_setClearLogicPosition},
			{"acs_setClearRealPosition",	(FARPROC*)&acs_setClearRealPosition},
			{"acs_setClearPosition",		(FARPROC*)&acs_setClearPosition},

			{"acs_getLogicSpeed",			(FARPROC*)&acs_getLogicSpeed},
			{"acs_getRealSpeed",			(FARPROC*)&acs_getRealSpeed},
			{"acs_setHomeSearchPos",		(FARPROC*)&acs_setHomeSearchPos},

			{"acs_getPinInput",				(FARPROC*)&acs_getPinInput},
			{"acs_getPinOutput",			(FARPROC*)&acs_getPinOutput},
			{"acs_getDigitalInput",			(FARPROC*)&acs_getDigitalInput},
			{"acs_getDriveAlarmStatus",		(FARPROC*)&acs_getDriveAlarmStatus},
						
			{"acs_ReadParamter",			(FARPROC*)&acs_ReadParamter},
			{"acs_WriteParamter",			(FARPROC*)&acs_WriteParamter},

			{"acs_getLogicRotationSpeed",	(FARPROC*)&acs_getLogicRotationSpeed},
			{"acs_getRealRotationSpeed",	(FARPROC*)&acs_getRealRotationSpeed},
			{"acs_getProgramStep",			(FARPROC*)&acs_getProgramStep},
			{"acs_getRemoteOutput",			(FARPROC*)&acs_getRemoteOutput},
			{"acs_getTemperature",			(FARPROC*)&acs_getTemperature},
			{"acs_getLoadFactor",			(FARPROC*)&acs_getLoadFactor},
			{"acs_getOperationStateH",		(FARPROC*)&acs_getOperationStateH},
			{"acs_getOperationStateL",		(FARPROC*)&acs_getOperationStateL},
			{"acs_getIOAxisStatus",			(FARPROC*)&acs_getIOAxisStatus},
			{"acs_getMotionStatus",			(FARPROC*)&acs_getMotionStatus},
			{"acs_getAllStatus",			(FARPROC*)&acs_getAllStatus},

			{"acs_setProgramCommand",		(FARPROC*)&acs_setProgramCommand},


			{NULL, NULL}
		};

		LIB_FUNCT* f = &func[0];
		while (f->ptr != NULL)
		{
			*(f->ptr) = GetProcAddress((HMODULE)hLibrary, f->name);
			if (!(*f->ptr))
			{
				FreeLibrary(hLibrary);
				return NULL;
			}
			f++;
		}

		return hLibrary;
	}
	catch (std::exception& e)
	{

	}

	return NULL;
}

void ACS_UnloadLibrary(HINSTANCE& hLibrary)
{
	try
	{
		if (hLibrary)
		{
			FreeLibrary(hLibrary);
		}
		hLibrary = NULL;
	}
	catch (std::exception & e)
	{

	}
}

#ifdef __cplusplus
}
#endif