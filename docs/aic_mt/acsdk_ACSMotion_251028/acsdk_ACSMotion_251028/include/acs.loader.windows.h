//---------------------------------------------------------------------------
#ifndef __ACS_LOADER_WINDOWS_
#define __ACS_LOADER_WINDOWS_
//---------------------------------------------------------------------------
#include <Windows.h>
#include "ac.sdk.libinfo.h"
#include "ac.sdk.logconfig.h"
#include "ac.sdk.motion.libinfo.h"
//---------------------------------------------------------------------------
#ifdef __cplusplus
extern "C"
{
#endif

	typedef int  (*DoOnJsonResult)		(const char*);
	typedef int  (*DoOnConnectStatus)	(int64_t aContext, const char *aMsg, int aStatus, const char *aBuff);

#ifdef _DLLEXPORT_ACSLOADER
	#define ACSLOADER_API __declspec(dllexport)
#else
	#ifdef _ACS_LOADER_C_
		#define EXTERN
	#else
		#define EXTERN extern
	#endif

	HINSTANCE ACS_Load(const char* libPath, const char* arch = "x64");
	HINSTANCE ACS_LoadLibrary(const char* lpLibFileName);
	void	  ACS_UnloadLibrary(HINSTANCE& hLibrary);

	EXTERN ACSDK_Info* (*acs_info)					();
	EXTERN int			(*acs_init)					(const char* aLibPath, const char* arch, int aProductType);
	EXTERN void			(*acs_free)					();

	EXTERN void*		(*acs_addDevice)			();
	EXTERN int			(*acs_deleteDevice)			(const void* aAxisHandle);
	EXTERN void			(*acs_ClearDevice)			();
    EXTERN int			(*acs_configProtocol)		(const void *aAxisHandle, int aProtocolTimeoutMs, int aRetryCount);
    EXTERN int			(*acs_configTCP)			(const void *aAxisHandle, const char *aAddress, int aPort, int aConnectionTimeoustMS,
													bool aAsyncConnect, bool aAutoReconnection, int aReconnectionIntervalMs,
													int aReconnectionCount);

	EXTERN void			(*acs_searchDevice)			(DoOnJsonResult aCallback);
	EXTERN void			(*acs_setLogConfig)			(const ACSDK_LogConfig& aLogConfig);
	EXTERN void*		(*acs_setLogLevel)			(int aLevel);

	EXTERN int			(*acs_connect)				(const void* aAxisHandle);
	EXTERN int			(*acs_disconnect)			(const void* aAxisHandle);

	EXTERN int			(*acs_ConnectAll)			();
	EXTERN int			(*acs_DisconnectAll)		();

	EXTERN int			(*acs_getConnectStatus)		(const void *aAxisHandle, DoOnConnectStatus aCallback, int64_t aContext);
	EXTERN int			(*acs_getVersion)			(const void* aAxisHandle, const char** aDriver, const char** aController, const char** aModelNamer);
	EXTERN int			(*acs_setSaveAllParamters)	(const void* aAxisHandle);

	EXTERN int			(*acs_setServoEnable)		(const void* aAxisHandle, bool aEnabled);
	EXTERN int			(*acs_getServoEnable)		(const void* aAxisHandle, bool& aEnabled);
	EXTERN int			(*acs_setReset)				(const void* aAxisHandle);
	EXTERN int			(*acs_setAlarmReset)		(const void* aAxisHandle);
	EXTERN int			(*acs_getAlarmType)			(const void* aAxisHandle, int& aAlarmType);

	EXTERN int			(*acs_setProgramStep)		(const void* aAxisHandle, int aStep);
	EXTERN int			(*acs_setStartProgramMode)	(const void* aAxisHandle);
	EXTERN int			(*acs_setStartIndexMode)	(const void* aAxisHandle);
	EXTERN int			(*acs_setProgramPause)		(const void* aAxisHandle);
	EXTERN int			(*acs_setSlowDownStop)		(const void* aAxisHandle);
	EXTERN int			(*acs_setEmergencyStop)		(const void* aAxisHandle);
	EXTERN int			(*acs_setHomeSearchMethod)	(const void* aAxisHandle, int aMethod);
	EXTERN int			(*acs_setStartHomeSearch)	(const void* aAxisHandle);
	EXTERN int			(*acs_setPositionOverride)	(const void* aAxisHandle, int aPosition);
	EXTERN int			(*acs_setSpeedOverride)		(const void* aAxisHandle, int aSpeed);
	EXTERN int			(*acs_setMoveAbsPos)		(const void* aAxisHandle,
													 int		aStartSpeed,
													 int		aMaxSpeed,
													 int		aAccelTime,
													 int		aDecelTime,
													 int		aPosition);
	EXTERN int			(*acs_setMoveIncPos)		(const void* aAxisHandle,
													 int		aStartSpeed,
													 int		aMaxSpeed,
													 int		aAccelTime,
													 int		aDecelTime,
													 int		aPosition);
	EXTERN int			(*acs_setMove)				(const void* aAxisHandle,
		 											 int		aCmdMode,
													 int		aStartSpeed,
													 int		aMaxSpeed,
													 int		aAccelTime,
													 int		aDecelTime);

	EXTERN int			(*acs_getInPosition)		(const void* aAxisHandle, bool& aInPosition);
	EXTERN int			(*acs_getLogicPosition)		(const void* aAxisHandle, int& aPosition);
	EXTERN int			(*acs_getRealPosition)		(const void* aAxisHandle, int& aPosition);

	EXTERN int			(*acs_setClearLogicPosition)(const void* aAxisHandle);
	EXTERN int			(*acs_setClearRealPosition)	(const void* aAxisHandle);
	EXTERN int			(*acs_setClearPosition)		(const void* aAxisHandle);

	EXTERN int			(*acs_getLogicSpeed)		(const void* aAxisHandle, int& aSpeed);
	EXTERN int			(*acs_getRealSpeed)			(const void* aAxisHandle, int& aSpeed);
	EXTERN int			(*acs_setHomeSearchPos)		(const void* aAxisHandle, int aPosition, int aMethod);

	EXTERN int			(*acs_getPinInput)			(const void* aAxisHandle, int& aInputStatus);
	EXTERN int			(*acs_getPinOutput)			(const void* aAxisHandle, int& aOutputStatus);
	EXTERN int			(*acs_getDigitalInput)		(const void* aAxisHandle, int aIndex, int& aInputStatus);
	EXTERN int			(*acs_getDriveAlarmStatus)	(const void* aAxisHandle, int& aAlarmStatusH, int& aAlarmStatusL);

	EXTERN int			(*acs_ReadParamter)			(const void* aAxisHandle,
													 const char* aCategory,
													 const char* aParameterName,
													 const char** aJsonRet);

	EXTERN int			(*acs_WriteParamter)		(const void* aAxisHandle,
													 const char* aCategory,
													 const char* aParameterName,
													 long		 aValue, 
													 const char** aJsonRet);

	EXTERN int			(*acs_getLogicRotationSpeed)	(const void* aAxisHandle, int& aSpeed);
	EXTERN int			(*acs_getRealRotationSpeed)		(const void* aAxisHandle, int& aSpeed);
	EXTERN int			(*acs_getProgramStep)			(const void* aAxisHandle, int& aStep);
	EXTERN int			(*acs_getRemoteOutput)			(const void* aAxisHandle, int& aOutputStatus);
	EXTERN int			(*acs_getTemperature)			(const void* aAxisHandle, int& aTemperature);
	EXTERN int			(*acs_getLoadFactor)			(const void* aAxisHandle, int& aLoadFactor);
	EXTERN int			(*acs_getOperationStateH)		(const void* aAxisHandle, int& aOperationState);
	EXTERN int			(*acs_getOperationStateL)		(const void* aAxisHandle, int& aOperationState);
    EXTERN int			(*acs_getIOAxisStatus)			(const void *aAxisHandle, const int64_t **aStatusBuf);
    EXTERN int			(*acs_getMotionStatus)			(const void *aAxisHandle, const int64_t **aStatusBuf);
    EXTERN int			(*acs_getAllStatus)				(const void *aAxisHandle, const int64_t **aStatusBuf);

	EXTERN int			(*acs_setProgramCommand)		(const void* aAxisHandle, int aStep, TProgData& progData);

#endif

#ifdef __cplusplus
}
#endif
//---------------------------------------------------------------------------
#endif