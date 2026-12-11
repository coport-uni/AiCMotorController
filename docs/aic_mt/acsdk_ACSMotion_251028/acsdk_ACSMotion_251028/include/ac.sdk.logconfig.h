
#pragma once

#ifndef ACSDK_LOGCONF
#define ACSDK_LOGCONF

//LOG LEVEL
#define ACLOG_LEVEL_TRACE		0	//default level
#define ACLOG_LEVEL_DEBUG		1
#define ACLOG_LEVEL_INFO		2
#define ACLOG_LEVEL_WARN		3
#define ACLOG_LEVEL_ERROR		4
#define ACLOG_LEVEL_CRITICAL	5
#define ACLOG_LEVEL_OFF			6

//LOG TYPE
#define ACLOG_TYPE_CONSOLE		0	//default type
#define ACLOG_TYPE_FILEBASIC	1	//특정 파일에 저장
#define ACLOG_TYPE_FILEROTATE	2	//일정 크기(N BYTE)만큼 N개 파일수만큼 ROTATE 저장, 
#define ACLOG_TYPE_DAILY		3	//특정시간에 새로 생성
#define ACLOG_TYPE_UDP			4	//udp

#ifndef _WIN32
#define ACLOG_TYPE_SYS			5	//syslog => linux/osx/freebsd
#endif

typedef struct _ACSDK_LogConfig
{
	int		type;
	int		flushLevel;				//로그 파일에 쓰기 레벨, off면 종료시 파일 저장
	
	char	logFileName[256];
	
	int		rotateFileSize, rotateFileNum;

	int		createHour, createMin;	

	char	udpHost[64];//255.255.255.255
	int		udpPort;
}ACSDK_LogConfig;



class ACSDKLogConfig
{
public:
	ACSDKLogConfig()
	{

	}

public:

	static void setLogConsol(ACSDK_LogConfig& aConfig)
	{
		aConfig.type = ACLOG_TYPE_CONSOLE;
	}

	static void setLogFileBasic(ACSDK_LogConfig& aConfig,
		const char* _logFileName,
		const int& _flushLevel = ACLOG_LEVEL_OFF)
	{
		aConfig.type = ACLOG_TYPE_FILEBASIC;
		memset(aConfig.logFileName, 0, sizeof(aConfig.logFileName));
		memcpy(aConfig.logFileName, _logFileName, strlen(_logFileName));
		if(_flushLevel > -1)
			aConfig.flushLevel = _flushLevel;
	}

	static void setLogFileRotate(ACSDK_LogConfig& aConfig,
		const char* _logFileName,
		const int& _rotateFileSize,
		const int& _rotateFileNum,
		const int& _flushLevel = ACLOG_LEVEL_OFF)
	{
		aConfig.type = ACLOG_TYPE_FILEROTATE;
		memset(aConfig.logFileName, 0, sizeof(aConfig.logFileName));
		memcpy(aConfig.logFileName, _logFileName, strlen(_logFileName));
		aConfig.logFileName[strlen(_logFileName)] = 0;
		aConfig.rotateFileSize = _rotateFileSize;
		aConfig.rotateFileNum = _rotateFileNum;
	}

	static void setLogFileDaily(ACSDK_LogConfig& aConfig,
		const char* _logFileName,
		const int& _createHour,
		const int& _createMin,
		const int& _flushLevel = ACLOG_LEVEL_OFF)
	{
		aConfig.type = ACLOG_TYPE_DAILY;
		memset(aConfig.logFileName, 0, sizeof(aConfig.logFileName));
		memcpy(aConfig.logFileName, _logFileName, strlen(_logFileName));
		aConfig.flushLevel = _flushLevel;
		aConfig.createHour = _createHour;
		aConfig.createMin = _createMin;
	}

	static void setLogUDP(ACSDK_LogConfig& aConfig,
		const char* _udpHost,
		const int& _udpPort)
	{
		aConfig.type = ACLOG_TYPE_UDP;
		memset(aConfig.udpHost, 0, sizeof(aConfig.udpHost));
		memcpy(aConfig.udpHost, _udpHost, strlen(_udpHost));
		aConfig.udpPort = _udpPort;
	}

#ifndef _WIN32
	static void setLogSys(ACSDK_LogConfig& aConfig)
	{
		aConfig.type = ACLOG_TYPE_SYS;
	}
#endif
};

//void ACSDK_LogConsol(ACSDK_LogConfig& aConfig)
//{
//	aConfig.type = ACLOG_TYPE_CONSOLE;
//}
//
//void ACSDK_LogFileBasic(ACSDK_LogConfig& aConfig, 
//	const char* _logFileName, 
//	const int& _flushLevel)
//{
//	aConfig.type = ACLOG_TYPE_FILEBASIC;
//	memcpy(aConfig.logFileName, _logFileName, sizeof(_logFileName));
//	aConfig.logFileName[sizeof(_logFileName)] = 0;
//	aConfig.flushLevel = _flushLevel;
//}
//
//void ACSDK_LogFileRotate(ACSDK_LogConfig& aConfig, 
//	const char* _logFileName, 	
//	const int& _rotateFileSize,
//	const int& _rotateFileNum, 
//	const int& _flushLevel= ACLOG_LEVEL_OFF)
//{
//	aConfig.type = ACLOG_TYPE_FILEROTATE;
//	memcpy(aConfig.logFileName, _logFileName, sizeof(_logFileName));
//	aConfig.flushLevel = _flushLevel;
//	aConfig.logFileName[sizeof(_logFileName)] = 0;
//	aConfig.rotateFileSize = _rotateFileSize;
//	aConfig.rotateFileNum = _rotateFileNum;
//}
//
//void ACSDK_LogFileDaily(ACSDK_LogConfig& aConfig, 
//	const char* _logFileName, 
//	const int& _createHour,
//	const int& _createMin, 
//	const int& _flushLevel= ACLOG_LEVEL_OFF)
//{
//	aConfig.type = ACLOG_TYPE_DAILY;
//	memcpy(aConfig.logFileName, _logFileName, sizeof(_logFileName));
//	aConfig.logFileName[sizeof(_logFileName)] = 0;
//	aConfig.flushLevel = _flushLevel;
//	aConfig.createHour = _createHour;
//	aConfig.createMin = _createMin;
//}
//
//#ifndef _WIN32
//void ACSDK_LogSys(ACSDK_LogConfig& aConfig)
//{
//	aConfig.type = ACLOG_TYPE_SYS;	
//}
//#endif

//_ACSDK_LogConfig(
//	const int& _type,
//	const char* _logFileName)
//	: type(_type)
//{
//	memcpy(logFileName, _logFileName, sizeof(_logFileName));
//	logFileName[sizeof(_logFileName)] = 0;
//}
//
//_ACSDK_LogConfig(
//	const int& _type,
//	const char* _logFileName,
//	const int& _rotateFileSize,
//	const int& _rotateFileNum)
//	: type(_type), rotateFileSize(_rotateFileSize), rotateFileNum(_rotateFileNum)
//{
//	memcpy(logFileName, _logFileName, sizeof(_logFileName));
//	logFileName[sizeof(_logFileName)] = 0;
//}
//
//_ACSDK_LogConfig(
//	const int& _type,
//	const int& _createHour,
//	const int& _createMin)
//	: type(_type), createHour(_createHour), createMin(_createMin)
//{
//	memset(logFileName, 0, sizeof(logFileName));
//}

#endif