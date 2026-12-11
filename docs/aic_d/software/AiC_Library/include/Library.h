#ifndef __LIBRARY_H__
#define __LIBRARY_H__

#ifdef DLL_EXPORT
#define DLLTYPE __declspec(dllexport)
#else
#define DLLTYPE __declspec(dllimport)
#endif //DLL_EXPORT

#if _MSC_VER > 1000

#pragma once

#endif // _MSC_VER > 1000

/* Buffer size */
#define BUFSIZE 4080
/* END----------- */

/* error message */
#define AIC_OK	0
#define AIC_INVALID_COMMAND	1
#define AIC_INVALID_ADDRESS	2
#define AIC_INVALID_ADDRESS_COUNT	3
#define AIC_INVALID_PROCESS	4
#define AIC_INVALID_PORT	5
#define AIC_INVALID_BAUDRATE	6
#define AIC_INVALID_PARITYBIT	7
#define AIC_INVALID_STOPBIT	8
#define AIC_INVALID_NODE	9
#define AIC_INVALID_DATA	10
#define AIC_INVLID_COMMUNICATION	11
#define AIC_CRC_ERROR	12
#define AIC_NO_RESPONSE_MESSAGE	13
/* END----------- */

/* Baudrate define */
#define AIC_BAUD_9600            9600
#define AIC_BAUD_19200           19200
#define AIC_BAUD_38400           38400
#define AIC_BAUD_57600           57600
#define AIC_BAUD_115200          115200
/* END----------- */

/* Baudrate define */
#define AIC_PARITY_NONE		0
#define AIC_PARITY_EVEN		1
#define AIC_PARITY_ODD		2
/* END----------- */

/* Baudrate define */
#define AIC_STOPBIT_1		0
#define AIC_STOPBIT_2		1
/* END----------- */

/* NODE ID */
#define Node01 0x01
#define Node02 0x02
#define Node03 0x03
#define Node04 0x04
#define Node05 0x05
#define Node06 0x06
#define Node07 0x07
#define Node08 0x08
#define Node09 0x09
#define Node10 0x0A
#define Node11 0x0B
#define Node12 0x0C
#define Node13 0x0D
#define Node14 0x0E
#define Node15 0x0F
#define Node16 0x10
#define Node17 0x11
#define Node18 0x12
#define Node19 0x13
#define Node20 0x14
#define Node21 0x15
#define Node22 0x16
#define Node23 0x17
#define Node24 0x18
#define Node25 0x19
#define Node26 0x1a
#define Node27 0x1b
#define Node28 0x1c
#define Node29 0x1d
#define Node30 0x1e
#define Node31 0x1f
#define Broadcast 0x81
/* END------------*/

typedef struct AIC_USEROUTPUTGROUP
{
	int iErrorState;
	bool bUserout[10];
} AIC_USEROUTPUTGROUP;


typedef struct AIC_BITSET
{
	int iErrorState;
	bool bLmtStopMod;
	bool bSCurve;
	bool bInputFilter;
	bool bSofLmtEnable;
	bool bPowHomStart;
	bool bPowPgmStart;
	bool bStopCurrentFix;
	bool bDrvStart;
	bool bSTEPSL0;
	bool bSTEPSL1;
	bool bSTEPSL2;
	bool bSTEPSL3;
	bool bSTEPSL4;
	bool bSTEPSL5;
	bool bMODE0;
	bool bMODE1;
	bool bPause;
	bool bStop;
	bool bEMG;
	bool bHOME;
	bool bALMReset;
	bool bServoOn;
	bool bLmtActLev;
	bool bUserInput0;
	bool bUserInput1;
	bool bUserInput2;
	bool bUserInput3;
	bool bUserInput4;
	bool bUserInput5;
	bool bUserInput6;
	bool bUserInput7;
	bool bUserInput8;
	bool bUserInput9;
	bool bSDMode;
} AIC_BITSET;

typedef struct AIC_INPUTGROUP
{
	int iErrorState;
	bool bDrvStart;
	bool bSTEPSL0;
	bool bSTEPSL1;
	bool bSTEPSL2;
	bool bSTEPSL3;
	bool bSTEPSL4;
	bool bSTEPSL5;
	bool bMODE0;
	bool bMODE1;
	bool bPause;
	bool bStop;
	bool bEMG;
	bool bHOME;
	bool bORG;
	bool bALMReset;
	bool bServoOn;
	bool bSofLmtP;
	bool bSofLmtM;
	bool bUserInput0;
	bool bUserInput1;
	bool bUserInput2;
	bool bUserInput3;
	bool bUserInput4;
	bool bUserInput5;
	bool bUserInput6;
	bool bUserInput7;
	bool bUserInput8;
	bool bUserInput9;
	bool bSDMode;
	bool bAlMSignal;
	bool bInposition;
	bool bCompare1;
	bool bCompare2;
} AIC_INPUTGROUP;


typedef struct AIC_HOMEGROUP
{
	int iErrorState;
	long lHomeMaxSpd;
	long lHomeStartSpd;
	int	iHomeAccTime;
	int iHomeDecTime;
	bool bHomeDir;
	long lHomeOffset;
	long lHomePos;
	bool bORGActLev;
	int iHomeTorque;
} AIC_HOMEGROUP;


typedef struct AIC_SOFTVERSION
{
	int iErrorState;
	char cModName[10];
	char cSofVer[7];

} SOFTVERSION;

typedef struct AIC_PGMDATA
{
	int iErrorState;
	int iCommand; // 명령어 
	int ParaStartSpd; // StartSpeedMode	
	int ParaMaxSpd; // MaxSpeedMode
	int ParaAccel; // AcctimeMode
	int ParaDecel; // DectimeMode
	bool ContinueEnable;
	bool SCurveEnable; // SCurveEnable
	long StartSpd; // StartSpeed
	long MaxSpd; // MaxSpeed
	int Accel; // Acc rate
	int Decel; // Dec rate
	int SCurv; // S Acctime
	long lPos; // position
	int iHomeMode; // HomeMode
	int nInputPtNo; // inputportNum
	int nJumpStep; // NextjumpNum
	int nOutPtNo; // outputportnum
	bool bOn; //bON
	int ParaOnTim; //OntimeMode
	int iOnTim; //ONtime
	int nRepCnt;  //repeat count;
	int ParaDelayTim; //DelaytimeMode
	int DelayTim; //delaytime
	int iCompareNo; //compareNo
	int iCompMode; //compareMode
	int iPulseWidth; //comparePalsewidth
	long lPulsePeriod; //pulsePeriod

} AIC_PGMDATA;

typedef struct PARALLELSTATE1
{
	int iErrorState;
	bool bDrvStart;
	bool bSTEPSL0;
	bool bSTEPSL1;
	bool bSTEPSL2;
	bool bSTEPSL3;
	bool bSTEPSL4;
	bool bSTEPSL5;
	bool bMODE0;
	bool bMODE1;
	bool bPause;
	bool bStop;
	bool bEMG;
	bool bHOME;
	bool bALMReset;
	bool bServoOn;
	bool bORG;
} PARALLELSTATE1;

typedef struct PARALLELSTATE2
{
	int iErrorState;
	bool bSofLmtP;
	bool bSofLmtM;
	bool bUserInput0;
	bool bUserInput1;
	bool bUserInput2;
	bool bUserInput3;
	bool bUserInput4;
	bool bUserInput5;
	bool bUserInput6;
	bool bUserInput7;
	bool bUserInput8;
	bool bUserInput9;
	bool bSDMode;

} PARALLELSTATE2;

typedef struct PARALLELSTATE3
{
	int iErrorState;
	bool bAlMSignal;
	bool bInposition;
	bool bCompare1;
	bool bCompare2;

} PARALLELSTATE3;

typedef struct AIC_ACTGROUP
{
	int iErrorState;
	long lStartSpd1;
	long lStartSpd2;
	long lStartSpd3;
	long lStartSpd4;
	long lStartSpd5;
	long lMaxSpd1;
	long lMaxSpd2;
	long lMaxSpd3;
	long lMaxSpd4;
	long lMaxSpd5;
	int iWaitTime1;
	int iWaitTime2;
	int iWaitTime3;
	int iWaitTime4;
	int iWaitTime5;
	int iAccTime1;
	int iAccTime2;
	int iAccTime3;
	int iAccTime4;
	int iAccTime5;
	int iDecTime1;
	int iDecTime2;
	int iDecTime3;
	int iDecTime4;
	int iDecTime5;
	int iSCurvTime;
	long lSoftLmtP;
	long lSoftLmtM;
	int iONTime1;
	int iONTime2;
	int iONTime3;
	int iONTime4;
	int iONTime5;
	int iComp1Mode;
	int iComp1Width;
	long lComp1Period;
	long lComp1Pos;
	int iComp2Mode;
	int iComp2Width;
	long lComp2Period;
	long lComp2Pos;
	int iMotorPulse;
	int iMotorResp;
	int iStopCrt;

} AIC_ACTGROUP;

typedef struct AIC_MonitorData
{
	int iErrorState;
	int iDriverMode;
	long lPosL;
	long lPosA;
	int iSpdL;
	int iSpdA;
	int iMotorRPM;
	int iCurStepNo;

	bool bOverCurErr;
	bool bOverSpdErr;
	bool bPosEstErr;
	bool bOverloadErr;
	bool bOverheatErr;
	bool bMotorConErr;
	bool bEncoderConErr;
	bool bRevivalVoltErr;

	bool bMotorAlignErr;
	bool bLogicalSpdErr;
	bool bSrcVoltErr;
	bool bInpositionErr;
	bool bMemoryErr;
	bool bEmgErr;
	bool bPgmErr;
	bool bInxErr;

	bool bHomeSearchErr;
	bool bSofLmtErrP;
	bool bSofLmtErrM;
	bool bHardLmtErrP;
	bool bHardLmtErrM;
	bool bOverloadWarn;

	bool bDrvStart;
	bool bSTEP[6];
	bool bMODE[2];
	bool bPause;
	bool bStop;
	bool bEMG;
	bool bHOME;
	bool bALMReset;
	bool bServoOn;
	bool bORG;
	bool bLmtP;
	bool bLmtM;
	bool bUserInput[9];

	bool bSDMode;
	bool bAlMSignal;
	bool bInposition;
	bool bCompare[2];
} MonitorData;

typedef struct AIC_CHECKGROUP
{
	int iErrorState;
	int iBoostVdc;
	int iSW1;
	bool bSW2;
	int iSourceVdc;
	int iRefVdc;
	int iTemperVdc;
	int iModel;

} AIC_CHECKGROUP;

typedef struct AIC_ERRORSTATE
{
	int iErrorState;
	bool bOverCurErr;
	bool bOverSpdErr;
	bool bPosEstErr;
	bool bOverloadErr;
	bool bOverheatErr;
	bool bMotorConErr;
	bool bEncoderConErr;
	bool bEEPROMErr;
	bool bSofLmtErrP;
	bool bSofLmtErrM;
	bool bHardLmtErrP;
	bool bHardLmtErrM;
	bool bEmgErr;
	bool bPgmErr;
	bool bInxErr;
	bool bHomeSearchErr;
} AIC_ERRORSTATE;

typedef struct AIC_MOTIONINFO
{
	int iErrorState;
	int iDriverMode;
	long lPosL;
	long lPosA;
	int iSpdL;
	int iSpdA;
	int iMotorRPM;
} AIC_MOTIONINFO;

/*초기화*/
extern "C" DLLTYPE int autaic_Open(int PortNum, int BaudRate, int Parity, int Stopbit);
extern "C" DLLTYPE int autaic_SetBaudrate(int PortNum, char nNodeId, int iBaudRate);
extern "C" DLLTYPE int autaic_SetParity(int PortNum, char nNodeId, int iParity);
extern "C" DLLTYPE int autaic_SetStopbit(int PortNum, char nNodeId, int iStopbit);
extern "C" DLLTYPE int autaic_SetResponseTime(int PortNum, char nNodeId, int iTime);
extern "C" DLLTYPE int autaic_SetReset(int PortNum, char nNodeId);
extern "C" DLLTYPE int autaic_SetALMReset(int PortNum, char nNodeId);
extern "C" DLLTYPE int autaic_ClrLogicalPos(int PortNum, char nNodeId);
extern "C" DLLTYPE int autaic_ClrActualPos(int PortNum, char nNodeId);

/*정지, 종료*/
extern "C" DLLTYPE int autaic_Close(int PortNum);
extern "C" DLLTYPE int autaic_SetEmgStop(int PortNum, char nNodeId);
extern "C" DLLTYPE int autaic_InstantStop(int PortNum, char nNodeId);
extern "C" DLLTYPE int autaic_SlowStop(int PortNum, char nNodeId);

/*파라미터 일반*/
extern "C" DLLTYPE int autaic_SetLmtStopMod(int PortNum, char nNodeId, bool bInstant);
extern "C" DLLTYPE int autaic_SetSCurve(int PortNum, char nNodeId, bool bEnable);
extern "C" DLLTYPE int autaic_SetInputFilter(int PortNum, char nNodeId, bool bFilter);
extern "C" DLLTYPE int autaic_SetSofLmtEnable(int PortNum, char nNodeId, bool bEnable);
extern "C" DLLTYPE int autaic_SetPowHomStart(int PortNum, char nNodeId, bool bEnable);
extern "C" DLLTYPE int autaic_SetPowPgmStart(int PortNum, char nNodeId, bool bEnable);
extern "C" DLLTYPE int autaic_SetStopCurrentFix(int PortNum, char nNodeId, bool bEnable);
extern "C" DLLTYPE int autaic_SetInputStart(int PortNum, char nNodeId, bool bActLev);
extern "C" DLLTYPE int autaic_SetInputStep0(int PortNum, char nNodeId, bool bActLev);
extern "C" DLLTYPE int autaic_SetInputStep1(int PortNum, char nNodeId, bool bActLev);
extern "C" DLLTYPE int autaic_SetInputStep2(int PortNum, char nNodeId, bool bActLev);
extern "C" DLLTYPE int autaic_SetInputStep3(int PortNum, char nNodeId, bool bActLev);
extern "C" DLLTYPE int autaic_SetInputStep4(int PortNum, char nNodeId, bool bActLev);
extern "C" DLLTYPE int autaic_SetInputStep5(int PortNum, char nNodeId, bool bActLev);
extern "C" DLLTYPE int autaic_SetInputMODE0(int PortNum, char nNodeId, bool bActLev);
extern "C" DLLTYPE int autaic_SetInputMODE1(int PortNum, char nNodeId, bool bActLev);
extern "C" DLLTYPE int autaic_SetInputPAUSE(int PortNum, char nNodeId, bool bActLev);
extern "C" DLLTYPE int autaic_SetInputSTOP(int PortNum, char nNodeId, bool bActLev);
extern "C" DLLTYPE int autaic_SetInputEMG(int PortNum, char nNodeId, bool bActLev);
extern "C" DLLTYPE int autaic_SetInputHOME(int PortNum, char nNodeId, bool bActLev);
extern "C" DLLTYPE int autaic_SetInputALMReset(int PortNum, char nNodeId, bool bActLev);
extern "C" DLLTYPE int autaic_SetInputServoOn(int PortNum, char nNodeId, bool bActLev);
extern "C" DLLTYPE int autaic_SetLmtActLev(int PortNum, char nNodeId, bool bLmtActLev);
extern "C" DLLTYPE int autaic_SetInputLev0(int PortNum, char nNodeId, bool bActLev);
extern "C" DLLTYPE int autaic_SetInputLev1(int PortNum, char nNodeId, bool bActLev);
extern "C" DLLTYPE int autaic_SetInputLev2(int PortNum, char nNodeId, bool bActLev);
extern "C" DLLTYPE int autaic_SetInputLev3(int PortNum, char nNodeId, bool bActLev);
extern "C" DLLTYPE int autaic_SetInputLev4(int PortNum, char nNodeId, bool bActLev);
extern "C" DLLTYPE int autaic_SetInputLev5(int PortNum, char nNodeId, bool bActLev);
extern "C" DLLTYPE int autaic_SetInputLev6(int PortNum, char nNodeId, bool bActLev);
extern "C" DLLTYPE int autaic_SetInputLev7(int PortNum, char nNodeId, bool bActLev);
extern "C" DLLTYPE int autaic_SetInputLev8(int PortNum, char nNodeId, bool bActLev);
extern "C" DLLTYPE int autaic_SetSDMode(int PortNum, char nNodeId, bool bActLev);
extern "C" DLLTYPE int autaic_SetControlMode(int PortNum, char nNodeId, bool bMode);
extern "C" DLLTYPE int autaic_SetMotorDir(int PortNum, char nNodeId, bool bDir);
extern "C" DLLTYPE int autaic_SetOutputMode(int PortNum, char nNodeId, bool bMode);

extern "C" DLLTYPE int autaic_GetLmtStopMod(int PortNum, char nNodeId, bool *bInstant);
extern "C" DLLTYPE int autaic_GetSCurve(int PortNum, char nNodeId, bool *bEnable);
extern "C" DLLTYPE int autaic_GetInputFilter(int PortNum, char nNodeId, bool *bFilter);
extern "C" DLLTYPE int autaic_GetSofLmtEnable(int PortNum, char nNodeId, bool *bEnable);
extern "C" DLLTYPE int autaic_GetPowHomStart(int PortNum, char nNodeId, bool *bEnable);
extern "C" DLLTYPE int autaic_GetPowPgmStart(int PortNum, char nNodeId, bool *bEnable);
extern "C" DLLTYPE int autaic_GetStopCurrentFix(int PortNum, char nNodeId, bool *bEnable);
extern "C" DLLTYPE int autaic_GetInputStart(int PortNum, char nNodeId, bool *bActLev);
extern "C" DLLTYPE int autaic_GetInputStep0(int PortNum, char nNodeId, bool *bActLev);
extern "C" DLLTYPE int autaic_GetInputStep1(int PortNum, char nNodeId, bool *bActLev);
extern "C" DLLTYPE int autaic_GetInputStep2(int PortNum, char nNodeId, bool *bActLev);
extern "C" DLLTYPE int autaic_GetInputStep3(int PortNum, char nNodeId, bool *bActLev);
extern "C" DLLTYPE int autaic_GetInputStep4(int PortNum, char nNodeId, bool *bActLev);
extern "C" DLLTYPE int autaic_GetInputStep5(int PortNum, char nNodeId, bool *bActLev);
extern "C" DLLTYPE int autaic_GetInputMODE0(int PortNum, char nNodeId, bool *bActLev);
extern "C" DLLTYPE int autaic_GetInputMODE1(int PortNum, char nNodeId, bool *bActLev);
extern "C" DLLTYPE int autaic_GetInputPAUSE(int PortNum, char nNodeId, bool *bActLev);
extern "C" DLLTYPE int autaic_GetInputSTOP(int PortNum, char nNodeId, bool *bActLev);
extern "C" DLLTYPE int autaic_GetInputEMG(int PortNum, char nNodeId, bool *bActLev);
extern "C" DLLTYPE int autaic_GetInputHOME(int PortNum, char nNodeId, bool *bActLev);
extern "C" DLLTYPE int autaic_GetInputALMReset(int PortNum, char nNodeId, bool *bActLev);
extern "C" DLLTYPE int autaic_GetInputServoOn(int PortNum, char nNodeId, bool *bActLev);
extern "C" DLLTYPE int autaic_GetLmtActLev(int PortNum, char nNodeId, bool *bLevel);
extern "C" DLLTYPE int autaic_GetInputLev0(int PortNum, char nNodeId, bool *bActLev);
extern "C" DLLTYPE int autaic_GetInputLev1(int PortNum, char nNodeId, bool *bActLev);
extern "C" DLLTYPE int autaic_GetInputLev2(int PortNum, char nNodeId, bool *bActLev);
extern "C" DLLTYPE int autaic_GetInputLev3(int PortNum, char nNodeId, bool *bActLev);
extern "C" DLLTYPE int autaic_GetInputLev4(int PortNum, char nNodeId, bool *bActLev);
extern "C" DLLTYPE int autaic_GetInputLev5(int PortNum, char nNodeId, bool *bActLev);
extern "C" DLLTYPE int autaic_GetInputLev6(int PortNum, char nNodeId, bool *bActLev);
extern "C" DLLTYPE int autaic_GetInputLev7(int PortNum, char nNodeId, bool *bActLev);
extern "C" DLLTYPE int autaic_GetInputLev8(int PortNum, char nNodeId, bool *bActLev);
extern "C" DLLTYPE int autaic_GetSDMode(int PortNum, char nNodeId, bool *bActLev);
extern "C" DLLTYPE int autaic_GetControlMode(int PortNum, char nNodeId, bool *bMode);
extern "C" DLLTYPE int autaic_GetMotorDir(int PortNum, char nNodeId, bool *bDir);
extern "C" DLLTYPE int autaic_GetOutputMode(int PortNum, char nNodeId, bool *bMode);
extern "C" DLLTYPE int autaic_GetBitSetGroup(int PortNum, char nNodeId, AIC_BITSET *pActLev);

/*파라미터 동작*/
extern "C" DLLTYPE int autaic_SetInitStartSpd(int PortNum, char nNodeId, long lStartSpd);
extern "C" DLLTYPE int autaic_SetInitMaxSpd(int PortNum, char nNodeId, long lMaxSpd);
extern "C" DLLTYPE int autaic_SetInitAccTime(int PortNum, char nNodeId, int iAccTime);
extern "C" DLLTYPE int autaic_SetInitDecTime(int PortNum, char nNodeId, int iDecTime);
extern "C" DLLTYPE int autaic_SetInitPosition(int PortNum, char nNodeId, long lPos);
extern "C" DLLTYPE int autaic_SetInitPgmStep(int PortNum, char nNodeId, int iStep);
extern "C" DLLTYPE int autaic_GetInitStartSpd(int PortNum, char nNodeId, long *lStartSpd);
extern "C" DLLTYPE int autaic_GetInitMaxSpd(int PortNum, char nNodeId, long *lMaxSpd);
extern "C" DLLTYPE int autaic_GetInitAccTime(int PortNum, char nNodeId, int *iAccTime);
extern "C" DLLTYPE int autaic_GetInitDecTime(int PortNum, char nNodeId, int *iDecTime);
extern "C" DLLTYPE int autaic_GetInitPosition(int PortNum, char nNodeId, long *lPos);
extern "C" DLLTYPE int autaic_GetInitPgmStep(int PortNum, char nNodeId, int *iStep);
extern "C" DLLTYPE int autaic_SetInitDrvSet(int PortNum, char nNodeId, long lStartSpd, long lMaxSpd, int iAccTime, int iDecTime);
extern "C" DLLTYPE int autaic_SetStrSpdChg(int PortNum, char nNodeId, long lStartSpd);
extern "C" DLLTYPE int autaic_SetMaxSpdChg(int PortNum, char nNodeId, long lMaxSpd);

extern "C" DLLTYPE int autaic_SetStartDrvSpd1(int PortNum, char nNodeId, long lDrvSpd);
extern "C" DLLTYPE int autaic_SetStartDrvSpd2(int PortNum, char nNodeId, long lDrvSpd);
extern "C" DLLTYPE int autaic_SetStartDrvSpd3(int PortNum, char nNodeId, long lDrvSpd);
extern "C" DLLTYPE int autaic_SetStartDrvSpd4(int PortNum, char nNodeId, long lDrvSpd);
extern "C" DLLTYPE int autaic_SetStartDrvSpd5(int PortNum, char nNodeId, long lDrvSpd);
extern "C" DLLTYPE int autaic_SetMaxDrvSpd1(int PortNum, char nNodeId, long lDrvSpd);
extern "C" DLLTYPE int autaic_SetMaxDrvSpd2(int PortNum, char nNodeId, long lDrvSpd);
extern "C" DLLTYPE int autaic_SetMaxDrvSpd3(int PortNum, char nNodeId, long lDrvSpd);
extern "C" DLLTYPE int autaic_SetMaxDrvSpd4(int PortNum, char nNodeId, long lDrvSpd);
extern "C" DLLTYPE int autaic_SetMaxDrvSpd5(int PortNum, char nNodeId, long lDrvSpd);
extern "C" DLLTYPE int autaic_SetDelayTime1(int PortNum, char nNodeId, int iDTime);
extern "C" DLLTYPE int autaic_SetDelayTime2(int PortNum, char nNodeId, int iDTime);
extern "C" DLLTYPE int autaic_SetDelayTime3(int PortNum, char nNodeId, int iDTime);
extern "C" DLLTYPE int autaic_SetDelayTime4(int PortNum, char nNodeId, int iDTime);
extern "C" DLLTYPE int autaic_SetDelayTime5(int PortNum, char nNodeId, int iDTime);
extern "C" DLLTYPE int autaic_SetAccTime1(int PortNum, char nNodeId, int iAccTime);
extern "C" DLLTYPE int autaic_SetAccTime2(int PortNum, char nNodeId, int iAccTime);
extern "C" DLLTYPE int autaic_SetAccTime3(int PortNum, char nNodeId, int iAccTime);
extern "C" DLLTYPE int autaic_SetAccTime4(int PortNum, char nNodeId, int iAccTime);
extern "C" DLLTYPE int autaic_SetAccTime5(int PortNum, char nNodeId, int iAccTime);
extern "C" DLLTYPE int autaic_SetDecTime1(int PortNum, char nNodeId, int iDecTime);
extern "C" DLLTYPE int autaic_SetDecTime2(int PortNum, char nNodeId, int iDecTime);
extern "C" DLLTYPE int autaic_SetDecTime3(int PortNum, char nNodeId, int iDecTime);
extern "C" DLLTYPE int autaic_SetDecTime4(int PortNum, char nNodeId, int iDecTime);
extern "C" DLLTYPE int autaic_SetDecTime5(int PortNum, char nNodeId, int iDecTime);
extern "C" DLLTYPE int autaic_SetSCurvTime(int PortNum, char nNodeId, int iSCTime);
extern "C" DLLTYPE int autaic_SetSofLmtPlus(int PortNum, char nNodeId, long lSofLmtP);
extern "C" DLLTYPE int autaic_SetSofLmtMinus(int PortNum, char nNodeId, long lSofLmtM);
extern "C" DLLTYPE int autaic_SetONTime1(int PortNum, char nNodeId, int iONTime);
extern "C" DLLTYPE int autaic_SetONTime2(int PortNum, char nNodeId, int iONTime);
extern "C" DLLTYPE int autaic_SetONTime3(int PortNum, char nNodeId, int iONTime);
extern "C" DLLTYPE int autaic_SetONTime4(int PortNum, char nNodeId, int iONTime);
extern "C" DLLTYPE int autaic_SetONTime5(int PortNum, char nNodeId, int iONTime);
extern "C" DLLTYPE int autaic_SetCompareMode1(int PortNum, char nNodeId, int iMode);
extern "C" DLLTYPE int autaic_SetCompare1PulseWidth(int PortNum, char nNodeId, int iWidth);
extern "C" DLLTYPE int autaic_SetCompare1Period(int PortNum, char nNodeId, long lPeriod);
extern "C" DLLTYPE int autaic_SetCompare1Position(int PortNum, char nNodeId, long lPos);
extern "C" DLLTYPE int autaic_SetCompareMode2(int PortNum, char nNodeId, int iMode);
extern "C" DLLTYPE int autaic_SetCompare2PulseWidth(int PortNum, char nNodeId, int iWidth);
extern "C" DLLTYPE int autaic_SetCompare2Period(int PortNum, char nNodeId, long lPeriod);
extern "C" DLLTYPE int autaic_SetCompare2Position(int PortNum, char nNodeId, long lPos);
extern "C" DLLTYPE int autaic_SetResolution(int PortNum, char nNodeId, int iResolution);
extern "C" DLLTYPE int autaic_SetMotorActResp(int PortNum, char nNodeId, int iActResp);
extern "C" DLLTYPE int autaic_SetStopCurrent(int PortNum, char nNodeId, int iStopCrt);

extern "C" DLLTYPE int autaic_GetStartDrvSpd1(int PortNum, char nNodeId, long *lDrvSpd);
extern "C" DLLTYPE int autaic_GetStartDrvSpd2(int PortNum, char nNodeId, long *lDrvSpd);
extern "C" DLLTYPE int autaic_GetStartDrvSpd3(int PortNum, char nNodeId, long *lDrvSpd);
extern "C" DLLTYPE int autaic_GetStartDrvSpd4(int PortNum, char nNodeId, long *lDrvSpd);
extern "C" DLLTYPE int autaic_GetStartDrvSpd5(int PortNum, char nNodeId, long *lDrvSpd);
extern "C" DLLTYPE int autaic_GetMaxDrvSpd1(int PortNum, char nNodeId, long *lDrvSpd);
extern "C" DLLTYPE int autaic_GetMaxDrvSpd2(int PortNum, char nNodeId, long *lDrvSpd);
extern "C" DLLTYPE int autaic_GetMaxDrvSpd3(int PortNum, char nNodeId, long *lDrvSpd);
extern "C" DLLTYPE int autaic_GetMaxDrvSpd4(int PortNum, char nNodeId, long *lDrvSpd);
extern "C" DLLTYPE int autaic_GetMaxDrvSpd5(int PortNum, char nNodeId, long *lDrvSpd);
extern "C" DLLTYPE int autaic_GetDelayTime1(int PortNum, char nNodeId, int *iDTime);
extern "C" DLLTYPE int autaic_GetDelayTime2(int PortNum, char nNodeId, int *iDTime);
extern "C" DLLTYPE int autaic_GetDelayTime3(int PortNum, char nNodeId, int *iDTime);
extern "C" DLLTYPE int autaic_GetDelayTime4(int PortNum, char nNodeId, int *iDTime);
extern "C" DLLTYPE int autaic_GetDelayTime5(int PortNum, char nNodeId, int *iDTime);
extern "C" DLLTYPE int autaic_GetAccTime1(int PortNum, char nNodeId, int *iAccTime);
extern "C" DLLTYPE int autaic_GetAccTime2(int PortNum, char nNodeId, int *iAccTime);
extern "C" DLLTYPE int autaic_GetAccTime3(int PortNum, char nNodeId, int *iAccTime);
extern "C" DLLTYPE int autaic_GetAccTime4(int PortNum, char nNodeId, int *iAccTime);
extern "C" DLLTYPE int autaic_GetAccTime5(int PortNum, char nNodeId, int *iAccTime);
extern "C" DLLTYPE int autaic_GetDecTime1(int PortNum, char nNodeId, int *iDecTime);
extern "C" DLLTYPE int autaic_GetDecTime2(int PortNum, char nNodeId, int *iDecTime);
extern "C" DLLTYPE int autaic_GetDecTime3(int PortNum, char nNodeId, int *iDecTime);
extern "C" DLLTYPE int autaic_GetDecTime4(int PortNum, char nNodeId, int *iDecTime);
extern "C" DLLTYPE int autaic_GetDecTime5(int PortNum, char nNodeId, int *iDecTime);
extern "C" DLLTYPE int autaic_GetSCurvTime(int PortNum, char nNodeId, int *iSCTime);
extern "C" DLLTYPE int autaic_GetSofLmtPlus(int PortNum, char nNodeId, long *lSofLmtP);
extern "C" DLLTYPE int autaic_GetSofLmtMinus(int PortNum, char nNodeId, long *lSofLmtM);
extern "C" DLLTYPE int autaic_GetONTime1(int PortNum, char nNodeId, int *iONTime);
extern "C" DLLTYPE int autaic_GetONTime2(int PortNum, char nNodeId, int *iONTime);
extern "C" DLLTYPE int autaic_GetONTime3(int PortNum, char nNodeId, int *iONTime);
extern "C" DLLTYPE int autaic_GetONTime4(int PortNum, char nNodeId, int *iONTime);
extern "C" DLLTYPE int autaic_GetONTime5(int PortNum, char nNodeId, int *iONTime);
extern "C" DLLTYPE int autaic_GetCompareMode1(int PortNum, char nNodeId, int *iMode);
extern "C" DLLTYPE int autaic_GetCompare1PulseWidth(int PortNum, char nNodeId, int *iWidth);
extern "C" DLLTYPE int autaic_GetCompare1Period(int PortNum, char nNodeId, long *lPeriod);
extern "C" DLLTYPE int autaic_GetCompare1Position(int PortNum, char nNodeId, long *lPos);
extern "C" DLLTYPE int autaic_GetCompareMode2(int PortNum, char nNodeId, int *iMode);
extern "C" DLLTYPE int autaic_GetCompare2PulseWidth(int PortNum, char nNodeId, int *iWidth);
extern "C" DLLTYPE int autaic_GetCompare2Period(int PortNum, char nNodeId, long *lPeriod);
extern "C" DLLTYPE int autaic_GetCompare2Position(int PortNum, char nNodeId, long *lPos);
extern "C" DLLTYPE int autaic_GetResolution(int PortNum, char nNodeId, int *iResolution);
extern "C" DLLTYPE int autaic_GetMotorActResp(int PortNum, char nNodeId, int *iActResp);
extern "C" DLLTYPE int autaic_GetStopCurrent(int PortNum, char nNodeId, int *iStopCrt);
extern "C" DLLTYPE int autaic_ActGroup(int PortNum, char nNodeId, AIC_ACTGROUP *pAGroup);

/*파라미터 원점복귀*/
extern "C" DLLTYPE int autaic_SetInitHomeRunMode(int PortNum, char nNodeId, int iMode);
extern "C" DLLTYPE int autaic_GetInitHomeRunMode(int PortNum, char nNodeId, int *iMode);

extern "C" DLLTYPE int autaic_SetHomeMaxSpd(int PortNum, char nNodeId, long lHomeMaxSpd);
extern "C" DLLTYPE int autaic_SetHomeStartSpd(int PortNum, char nNodeId, long lHomeStartSpd);
extern "C" DLLTYPE int autaic_SetHomeAccTime(int PortNum, char nNodeId, int iAccTime);
extern "C" DLLTYPE int autaic_SetHomeDecTime(int PortNum, char nNodeId, int iDecTime);
extern "C" DLLTYPE int autaic_SetHomeDir(int PortNum, char nNodeId, bool bDir);
extern "C" DLLTYPE int autaic_SetHomeOffset(int PortNum, char nNodeId, long lOffset);
extern "C" DLLTYPE int autaic_SetHomePos(int PortNum, char nNodeId, long lPos);
extern "C" DLLTYPE int autaic_SetORGSigLev(int PortNum, char nNodeId, bool bLev);
extern "C" DLLTYPE int autaic_SetHomeTorque(int PortNum, char nNodeId, int iTorque);

extern "C" DLLTYPE int autaic_GetHomeMaxSpd(int PortNum, char nNodeId, long *lHomeMaxSpd);
extern "C" DLLTYPE int autaic_GetHomeStartSpd(int PortNum, char nNodeId, long *lHomeStartSpd);
extern "C" DLLTYPE int autaic_GetHomeAccTime(int PortNum, char nNodeId, int *iAccTime);
extern "C" DLLTYPE int autaic_GetHomeDecTime(int PortNum, char nNodeId, int *iDecTime);
extern "C" DLLTYPE int autaic_GetHomeDir(int PortNum, char nNodeId, bool *bDir);
extern "C" DLLTYPE int autaic_GetHomeOffset(int PortNum, char nNodeId, long *lOffset);
extern "C" DLLTYPE int autaic_GetHomePos(int PortNum, char nNodeId, long *lPos);
extern "C" DLLTYPE int autaic_GetORGSigLev(int PortNum, char nNodeId, bool *bLev);
extern "C" DLLTYPE int autaic_GetHomeTorque(int PortNum, char nNodeId, int *iTorque);
extern "C" DLLTYPE int autaic_GetHomeGroup(int PortNum, char nNodeId, AIC_HOMEGROUP *pHGroup);

/*I/O제어*/
extern "C" DLLTYPE int autaic_SetUserOut0(int PortNum, char nNodeId, bool bOn);
extern "C" DLLTYPE int autaic_SetUserOut1(int PortNum, char nNodeId, bool bOn);
extern "C" DLLTYPE int autaic_SetUserOut2(int PortNum, char nNodeId, bool bOn);
extern "C" DLLTYPE int autaic_SetUserOut3(int PortNum, char nNodeId, bool bOn);
extern "C" DLLTYPE int autaic_SetUserOut4(int PortNum, char nNodeId, bool bOn);
extern "C" DLLTYPE int autaic_SetUserOut5(int PortNum, char nNodeId, bool bOn);
extern "C" DLLTYPE int autaic_SetUserOut6(int PortNum, char nNodeId, bool bOn);
extern "C" DLLTYPE int autaic_SetUserOut7(int PortNum, char nNodeId, bool bOn);
extern "C" DLLTYPE int autaic_SetUserOut8(int PortNum, char nNodeId, bool bOn);
extern "C" DLLTYPE int autaic_SetUserOut9(int PortNum, char nNodeId, bool bOn);

extern "C" DLLTYPE int autaic_GetUserOut0(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_GetUserOut1(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_GetUserOut2(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_GetUserOut3(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_GetUserOut4(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_GetUserOut5(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_GetUserOut6(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_GetUserOut7(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_GetUserOut8(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_GetUserOut9(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_GetUserOutGroup(int PortNum, char nNodeId, AIC_USEROUTPUTGROUP *pOn);

extern "C" DLLTYPE int autaic_exGetDrvStart(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetSTEPSL0(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetSTEPSL1(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetSTEPSL2(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetSTEPSL3(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetSTEPSL4(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetSTEPSL5(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetMODE0(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetMODE1(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetPause(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetSlowStop(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetEMGStop(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetHomeRun(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetORG(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetALMReset(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetServoOn(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetLimitPlus(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetLimitMinus(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetUserInput0(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetUserInput1(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetUserInput2(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetUserInput3(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetUserInput4(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetUserInput5(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetUserInput6(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetUserInput7(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetUserInput8(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetUserInput9(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetSDmode(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetALMSignal(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetInposition(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetCompare1(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_exGetCompare2(int PortNum, char nNodeId, bool *bOn);
extern "C" DLLTYPE int autaic_GetExInputGroup(int PortNum, char nNodeId, AIC_INPUTGROUP *pInput);

/*동작제어*/
extern "C" DLLTYPE int autaic_ContPulseCW(int PortNum, char nNodeId);
extern "C" DLLTYPE int autaic_ContPulseCCW(int PortNum, char nNodeId);
extern "C" DLLTYPE int autaic_ABSMove(int PortNum, char nNodeId);
extern "C" DLLTYPE int autaic_INCMove(int PortNum, char nNodeId);
extern "C" DLLTYPE int autaic_HomeModeRun(int PortNum, char nNodeId);

/*프로그램 제어*/
extern "C" DLLTYPE int autaic_IndexModeRun(int PortNum, char nNodeId);
extern "C" DLLTYPE int autaic_PgmModeRun(int PortNum, char nNodeId);
extern "C" DLLTYPE int autaic_PgmPause(int PortNum, char nNodeId);
extern "C" DLLTYPE int autaic_PgmStop(int PortNum, char nNodeId);

extern "C" DLLTYPE int autaic_PgmABS(int PortNum, char nNodeId, int nStepNo, int ParaStartSpd, long StartSpd, int ParaMaxSpd, long MaxSpd, int ParaAccel, int Accel, int ParaDecel, int Decel, long lPos, bool SCurveEnable, int iSCurvTime, bool ContinueEnable);
extern "C" DLLTYPE int autaic_PgmINC(int PortNum, char nNodeId, int nStepNo, int ParaStartSpd, long StartSpd, int ParaMaxSpd, long MaxSpd, int ParaAccel, int Accel, int ParaDecel, int Decel, long lPos, bool SCurveEnable, int iSCurvTime, bool ContinueEnable);
extern "C" DLLTYPE int autaic_PgmHOM(int PortNum, char nNodeId, int nStepNo, int iHomeMode);
extern "C" DLLTYPE int autaic_PgmICJ(int PortNum, char nNodeId, int nStepNo, int nJumpStep, int nInputPtNo);
extern "C" DLLTYPE int autaic_PgmIRD(int PortNum, char nNodeId, int nStepNo, int nOutPtNo);
extern "C" DLLTYPE int autaic_PgmOPC(int PortNum, char nNodeId, int nStepNo, int nOutPtNo, bool bOn);
extern "C" DLLTYPE int autaic_PgmOPT(int PortNum, char nNodeId, int nStepNo, int nOutPtNo, int ParaOnTim, int iOnTim, bool bOn);
extern "C" DLLTYPE int autaic_PgmJMP(int PortNum, char nNodeId, int nStepNo, int nJumpStep);
extern "C" DLLTYPE int autaic_PgmREP(int PortNum, char nNodeId, int nStepNo, int nRepCnt);
extern "C" DLLTYPE int autaic_PgmRPE(int PortNum, char nNodeId, int nStepNo);
extern "C" DLLTYPE int autaic_PgmEND(int PortNum, char nNodeId, int nStepNo);
extern "C" DLLTYPE int autaic_PgmPOS(int PortNum, char nNodeId, int nStepNo, long lPos);
extern "C" DLLTYPE int autaic_PgmTIM(int PortNum, char nNodeId, int nStepNo, int ParaDelayTim, int DelayTim);
extern "C" DLLTYPE int autaic_PgmCMP(int PortNum, char nNodeId, int nStepNo, int iCompareNo, int iCompMode, int iPulseWidth, long lPulsePeriod, long lPos);

extern "C" DLLTYPE int autaic_PgmDelAll(int PortNum, char nNodeId);
extern "C" DLLTYPE int autaic_PgmDelStep(int PortNum, char nNodeId, int nStepNo);
extern "C" DLLTYPE int autaic_GetPgmData(int PortNum, char nNodeId, int nStepNo, AIC_PGMDATA* pPgmData);

/*모니터링 데이터*/
extern "C" DLLTYPE int autaic_GetDriverMode(int PortNum, char nNodeId, int *iDrvMode);
extern "C" DLLTYPE int autaic_GetLogicalPos(int PortNum, char nNodeId, long *lPos);
extern "C" DLLTYPE int autaic_GetActualPos(int PortNum, char nNodeId, long *lPos);
extern "C" DLLTYPE int autaic_GetLogicalDrvSpd(int PortNum, char nNodeId, long *lDrvSpd);
extern "C" DLLTYPE int autaic_GetActualDrvSpd(int PortNum, char nNodeId, long *lDrvSpd);
extern "C" DLLTYPE int autaic_GetMotorRPM(int PortNum, char nNodeId, int *iMotorRPM);
extern "C" DLLTYPE int autaic_GetCurPgmNo(int PortNum, char nNodeId, int *iCurPgmNo);

extern "C" DLLTYPE int autaic_GetErrorSt(int PortNum, char nNodeId, AIC_ERRORSTATE *pError);
extern "C" DLLTYPE int autaic_GetParallelIO1(int PortNum, char nNodeId, PARALLELSTATE1 *pState);
extern "C" DLLTYPE int autaic_GetParallelIO2(int PortNum, char nNodeId, PARALLELSTATE2 *pState);
extern "C" DLLTYPE int autaic_GetParallelIO3(int PortNum, char nNodeId, PARALLELSTATE3 *pState);
extern "C" DLLTYPE int autaic_MonitorData(int PortNum, char nNodeId, AIC_MonitorData *pMData);

/*제품정보*/
extern "C" DLLTYPE int autaic_GetSofVer(int PortNum, char nNodeId, AIC_SOFTVERSION *pVersion);
extern "C" DLLTYPE int autaic_GetModName(int PortNum, char nNodeId, AIC_SOFTVERSION *pVersion);
extern "C" DLLTYPE int autaic_GetCoilStatusStartAddress(int PortNum, char nNodeId, int *iAddr);
extern "C" DLLTYPE int autaic_GetCoilStatusQuantity(int PortNum, char nNodeId, int *iAddr);
extern "C" DLLTYPE int autaic_GetInputStatusStartAddress(int PortNum, char nNodeId, int *iAddr);
extern "C" DLLTYPE int autaic_GetInputStatusQuantity(int PortNum, char nNodeId, int *iAddr);
extern "C" DLLTYPE int autaic_GetHoldingRegisterStartAddress(int PortNum, char nNodeId, int *iAddr);
extern "C" DLLTYPE int autaic_GetHoldingRegisterQuantity(int PortNum, char nNodeId, int *iAddr);
extern "C" DLLTYPE int autaic_GetInputRegisterStartAddress(int PortNum, char nNodeId, int *iAddr);
extern "C" DLLTYPE int autaic_GetInputRegisterQuantity(int PortNum, char nNodeId, int *iAddr);


#endif