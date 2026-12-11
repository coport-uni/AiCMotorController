#include <iostream>
#include <fstream>

#include "ac.sdk.common.h"
#include "acs.loader.h"

struct Parameter {
	std::string category;
	std::string parameterName;
	char rw[3]; // 'RW' or 'R' or 'W' for read or write
	int value; 
};

struct InformationGroup {
	Parameter DriverSWVersion;
	Parameter ControllerSWVersion;
	Parameter Model;
};

struct OperationControlGroup {
	Parameter ServoOnOff;
	Parameter StartSpeed;
	Parameter MaxSpeed;
	Parameter AccelTime;
	Parameter DecelTime;
	Parameter SetPosition;
	Parameter ProgramStep;
	Parameter HomeSearchMethod;
	Parameter Command;
};

struct MonitoringDataGroup {
	Parameter RunningMode;
	Parameter LogicPosition;
	Parameter RealPosition;
	Parameter LogicSpeed;
	Parameter RealSpeed;
	Parameter LogicRotationSpeed;
	Parameter RealRotationSpeed;
	Parameter ProgramStep;
	Parameter Alarm;
	Parameter Warning;
	Parameter PinInputStatus;
	Parameter PinOutputStatus;
	Parameter DigitalInputStatus1;
	Parameter DigitalInputStatus2;
	Parameter DigitalInputStatus3;
	Parameter RemoteOutput;
	Parameter Temperature;
	Parameter LoadFactor;
	Parameter OperationStateH;
	Parameter OperationStateL;
	Parameter MinimumPositionSettingRange;
	Parameter MaximumPositionSettingRange;
};

struct InputOutputSettingsGroup{
	Parameter PinInputLevel;
	Parameter Input1InputFilter;
	Parameter Input2InputFilter;
	Parameter Input3InputFilter;
	Parameter Input4InputFilter;
	Parameter Input5InputFilter;
	Parameter Input6InputFilter;
	Parameter Input7InputFilter;
	Parameter Input8InputFilter;
	Parameter Input9InputFilter;
	Parameter AssignInput1;
	Parameter AssignInput2;
	Parameter AssignInput3;
	Parameter AssignInput4;
	Parameter AssignInput5;
	Parameter AssignInput6;
	Parameter AssignInput7;
	Parameter AssignInput8;
	Parameter AssignInput9;
	Parameter RemoteAssignInput1;
	Parameter RemoteAssignInput2;
	Parameter RemoteAssignInput3;
	Parameter RemoteAssignInput4;
	Parameter RemoteAssignInput5;
	Parameter RemoteAssignInput6;
	Parameter RemoteAssignInput7;
	Parameter RemoteAssignInput8;
	Parameter RemoteInputCommand;
	Parameter PinOutputMaskLevel;
	Parameter AssignOutput1;
	Parameter AssignOutput2;
	Parameter AssignOutput3;
	Parameter AssignOutput4;
	Parameter AssignOutput5;
	Parameter AssignOutput6;
	Parameter CommandUserOutput;
	Parameter RemoteAssignOutput1;
	Parameter RemoteAssignOutput2;
	Parameter RemoteAssignOutput3;
	Parameter RemoteAssignOutput4;
	Parameter RemoteAssignOutput5;
	Parameter RemoteAssignOutput6;
	Parameter RemoteAssignOutput7;
	Parameter RemoteAssignOutput8;
	Parameter RemoteOutputStatus;
	Parameter PinOutputStatus;
	Parameter PinInputStatus;
};

struct CommunicationGroup {
	Parameter MACAddress0;
	Parameter MACAddress1;
	Parameter MACAddress2;
	Parameter SetIPAddress0;
	Parameter SetIPAddress1;
	Parameter SetSubnetMask0;
	Parameter SetSubnetMask1;
	Parameter SetGateway0;
	Parameter SetGateway1;
	Parameter SetDNSServer0;
	Parameter SetDNSServer1;
	Parameter TCPPortNumber;
	Parameter CurrentIPAddress0;
	Parameter CurrentIPAddress1;
	Parameter CurrentSubnetMask0;
	Parameter CurrentSubnetMask1;
	Parameter CurrentGateway0;
	Parameter CurrentGateway1;
	Parameter DHCPLeaseremainingtime;
	Parameter SaveCurrentNetwork;
};

struct BitSettingsGroup {
	Parameter LimitStopMode;
	Parameter SCurve;
	Parameter SoftwareLimit;
	Parameter PowerOnHomeSearchStart;
	Parameter PowerOnProgramStart;
	Parameter StopCurrentFix;
	Parameter MotorDir;
	Parameter OutputModeAlarm;
	Parameter ORGSignalLevel;
	Parameter LimitSignalLevel;
	Parameter Input1SignalLevel;
	Parameter Input2SignalLevel;
	Parameter Input3SignalLevel;
	Parameter Input4SignalLevel;
	Parameter Input5SignalLevel;
	Parameter Input6SignalLevel;
	Parameter Input7SignalLevel;
	Parameter Input8SignalLevel;
	Parameter Input9SignalLevel;
	Parameter RemoteInput1Command;
	Parameter RemoteInput2Command;
	Parameter RemoteInput3Command;
	Parameter RemoteInput4Command;
	Parameter RemoteInput5Command;
	Parameter RemoteInput6Command;
	Parameter RemoteInput7Command;
	Parameter RemoteInput8Command;
	Parameter Output1SignalLevel;
	Parameter Output2SignalLevel;
	Parameter Output3SignalLevel;
	Parameter Output4SignalLevel;
	Parameter Output5SignalLevel;
	Parameter Output6SignalLevel;
	Parameter Output1BitMaskSet;
	Parameter Output2BitMaskSet;
	Parameter Output3BitMaskSet;
	Parameter Output4BitMaskSet;
	Parameter Output5BitMaskSet;
	Parameter Output6BitMaskSet;
	Parameter User1Output;
	Parameter User2Output;
	Parameter User3Output;
	Parameter User4Output;
	Parameter User5Output;
	Parameter User6Output;
	Parameter BrakeOff;
	Parameter ServoOn;
};

struct ORGParametersSettingsGroup {
	Parameter HomeSearchMaxSpeed;
	Parameter HomeSearchMinSpeed;
	Parameter HomeSearchAccelerationTime;
	Parameter HomeSearchDecelerationTime;
	Parameter HomeSearchDirection;
	Parameter HomeSearchOffset;
	Parameter HomeSearchPositionSet;
	Parameter HomeSearchLevel;
	Parameter HomeSearchTorque;
	Parameter HomeSearchCommandType;
	Parameter HomeSearchComplete;
};

struct OperationParametersSettingsGroup {
	Parameter StartSpeed1;
	Parameter StartSpeed2;
	Parameter StartSpeed3;
	Parameter StartSpeed4;
	Parameter StartSpeed5;
	Parameter MaxSpeed1;
	Parameter MaxSpeed2;
	Parameter MaxSpeed3;
	Parameter MaxSpeed4;
	Parameter MaxSpeed5;
	Parameter DelayTime1;
	Parameter DelayTime2;
	Parameter DelayTime3;
	Parameter DelayTime4;
	Parameter DelayTime5;
	Parameter AccelerationTime1;
	Parameter AccelerationTime2;
	Parameter AccelerationTime3;
	Parameter AccelerationTime4;
	Parameter AccelerationTime5;
	Parameter DecelerationTime1;
	Parameter DecelerationTime2;
	Parameter DecelerationTime3;
	Parameter DecelerationTime4;
	Parameter DecelerationTime5;
	Parameter SCurveAccDecTime;
	Parameter SoftwareLimitPlus;
	Parameter SoftwareLimitMinus;
	Parameter OnTime1;
	Parameter OnTime2;
	Parameter OnTime3;
	Parameter OnTime4;
	Parameter OnTime5;
	Parameter Compare1Mode;
	Parameter Compare1PulseWidth;
	Parameter Compare1Period;
	Parameter Compare1Position;
	Parameter Compare2Mode;
	Parameter Compare2PulseWidth;
	Parameter Compare2Period;
	Parameter Compare2Position;
	Parameter Resolution;
	Parameter SpeedFilter;
	Parameter StopCurrent;
	Parameter PIGain;
	Parameter InPosition;
	Parameter PGAIN;
	Parameter IGAIN;
	Parameter OperationActiveLevel;
	Parameter SaveParameters;
	Parameter ResetSettings;
	Parameter DeleteProgram;
};

struct InputOutputStatusGroup {
	Parameter ORG;
	Parameter LimitPlus;
	Parameter LimitMinus;
	Parameter Input1;
	Parameter Input2;
	Parameter Input3;
	Parameter Input4;
	Parameter Input5;
	Parameter Input6;
	Parameter Input7;
	Parameter Input8;
	Parameter Input9;
	Parameter Output1;
	Parameter Output2;
	Parameter Output3;
	Parameter Output4;
	Parameter Output5;
	Parameter Output6;
	Parameter UserInput1;
	Parameter UserInput2;
	Parameter UserInput3;
	Parameter UserInput4;
	Parameter UserInput5;
	Parameter UserInput6;
	Parameter UserInput7;
	Parameter UserInput8;
	Parameter UserInput9;
	Parameter RemoteOutput1;
	Parameter RemoteOutput2;
	Parameter RemoteOutput3;
	Parameter RemoteOutput4;
	Parameter RemoteOutput5;
	Parameter RemoteOutput6;
	Parameter RemoteOutput7;
	Parameter RemoteOutput8;
	Parameter ServoOnOutput;
	Parameter AlarmOutput;
	Parameter InPositionOutput;
	Parameter Compare1Output;
	Parameter Compare2Output;
	Parameter WarningOutput;
	Parameter BrakeOutput;
	Parameter Reset;
	Parameter EMG;
	Parameter AlarmReset;
	Parameter ClearLogicPosition;
	Parameter ClearRealPosition;
	Parameter RunCW;
	Parameter RunCCW;
	Parameter GoAbsolutePosition;
	Parameter GoIncrementalPosition;
	Parameter StartIndexMode;
	Parameter StartProgramMode;
	Parameter HomeSearch;
	Parameter StopDirect;
	Parameter SlowDownStop;
	Parameter Pause;
	Parameter StopProgramMode;
	Parameter PositionOverride;
	Parameter ServoOn;
	Parameter SaveParameter;
};



struct Command {
	Parameter commandParam;
};

char gOSArch[32] = {0,};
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
//① 설       명  :  Information
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void testReadInformation(void *aSdkHandle)
{
    const char *jsonOut = NULL;
    int iRet;

    // Read Driver SW Version
    iRet = acs_ReadParamter(aSdkHandle, "Information", "Driver SW Version", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Driver SW Version: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Driver SW Version) failed: %d\n", iRet);
    }

    // Read Controller SW Version
    iRet = acs_ReadParamter(aSdkHandle, "Information", "Controller SW Version", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Controller SW Version: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Controller SW Version) failed: %d\n", iRet);
    }

    // Read Model
    iRet = acs_ReadParamter(aSdkHandle, "Information", "Model", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Model: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Model) failed: %d\n", iRet);
    }
}

//-------------------------------------------------------------------------------
//① 설       명  : Operation Control Group
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void testReadOperationControlGroup(void *aSdkHandle)
{
    const char *jsonOut = NULL;
    int iRet;

    // Read Servo On/Off
    iRet = acs_ReadParamter(aSdkHandle, "Operation Control Group", "Servo On/Off", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Servo On/Off: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Servo On/Off) failed: %d\n", iRet);
    }

    // Read Start Speed
    iRet = acs_ReadParamter(aSdkHandle, "Operation Control Group", "Start Speed", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Start Speed: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Start Speed) failed: %d\n", iRet);
    }

    // Read Max Speed
    iRet = acs_ReadParamter(aSdkHandle, "Operation Control Group", "Max Speed", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Max Speed: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Max Speed) failed: %d\n", iRet);
    }

    // Read Accel Time
    iRet = acs_ReadParamter(aSdkHandle, "Operation Control Group", "Accel Time", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Accel Time: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Accel Time) failed: %d\n", iRet);
    }

    // Read Decel Time
    iRet = acs_ReadParamter(aSdkHandle, "Operation Control Group", "Decel Time", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Decel Time: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Decel Time) failed: %d\n", iRet);
    }

    // Read Set Position
    iRet = acs_ReadParamter(aSdkHandle, "Operation Control Group", "Set Position", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Set Position: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Set Position) failed: %d\n", iRet);
    }

    // Read Program Step
    iRet = acs_ReadParamter(aSdkHandle, "Operation Control Group", "Program Step", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Program Step: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Program Step) failed: %d\n", iRet);
    }

    // Read Home Search Method
    iRet = acs_ReadParamter(aSdkHandle, "Operation Control Group", "Home Search Method", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Home Search Method: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Home Search Method) failed: %d\n", iRet);
    }

}



//-------------------------------------------------------------------------------
//① 설       명  : Monitoring Data Group
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void testReadMonitoringDataGroup(void *aSdkHandle)
{
    const char *jsonOut = NULL;
    int iRet;

    // Read Running Mode
    iRet = acs_ReadParamter(aSdkHandle, "Monitoring Data Group", "Running Mode", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Running Mode: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Running Mode) failed: %d\n", iRet);
    }

    // Read Logic Position
    iRet = acs_ReadParamter(aSdkHandle, "Monitoring Data Group", "Logic Position", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Logic Position: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Logic Position) failed: %d\n", iRet);
    }

    // Read Real Position
    iRet = acs_ReadParamter(aSdkHandle, "Monitoring Data Group", "Real Position", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Real Position: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Real Position) failed: %d\n", iRet);
    }

    // Read Logic Speed
    iRet = acs_ReadParamter(aSdkHandle, "Monitoring Data Group", "Logic Speed", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Logic Speed: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Logic Speed) failed: %d\n", iRet);
    }

    // Read Real Speed
    iRet = acs_ReadParamter(aSdkHandle, "Monitoring Data Group", "Real Speed", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Real Speed: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Real Speed) failed: %d\n", iRet);
    }

    // Read Logic Rotation Speed
    iRet = acs_ReadParamter(aSdkHandle, "Monitoring Data Group", "Logic Rotation Speed", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Logic Rotation Speed: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Logic Rotation Speed) failed: %d\n", iRet);
    }

    // Read Real Rotation Speed
    iRet = acs_ReadParamter(aSdkHandle, "Monitoring Data Group", "Real Rotation Speed", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Real Rotation Speed: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Real Rotation Speed) failed: %d\n", iRet);
    }

    // Read Program Step
    iRet = acs_ReadParamter(aSdkHandle, "Monitoring Data Group", "Program Step", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Program Step: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Program Step) failed: %d\n", iRet);
    }

    // Read Alarm
    iRet = acs_ReadParamter(aSdkHandle, "Monitoring Data Group", "Alarm", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Alarm: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Alarm) failed: %d\n", iRet);
    }

    // Read Warning
    iRet = acs_ReadParamter(aSdkHandle, "Monitoring Data Group", "Warning", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Warning: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Warning) failed: %d\n", iRet);
    }

    // Read Pin Input Status
    iRet = acs_ReadParamter(aSdkHandle, "Monitoring Data Group", "Pin Input Status", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Pin Input Status: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Pin Input Status) failed: %d\n", iRet);
    }

    // Read Pin Output Status
    iRet = acs_ReadParamter(aSdkHandle, "Monitoring Data Group", "Pin Output Status", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Pin Output Status: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Pin Output Status) failed: %d\n", iRet);
    }

    // Read Digital Input Status1
    iRet = acs_ReadParamter(aSdkHandle, "Monitoring Data Group", "Digital Input Status1", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Digital Input Status1: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Digital Input Status1) failed: %d\n", iRet);
    }

    // Read Digital Input Status2
    iRet = acs_ReadParamter(aSdkHandle, "Monitoring Data Group", "Digital Input Status2", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Digital Input Status2: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Digital Input Status2) failed: %d\n", iRet);
    }

    // Read Digital Input Status3
    iRet = acs_ReadParamter(aSdkHandle, "Monitoring Data Group", "Digital Input Status3", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Digital Input Status3: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Digital Input Status3) failed: %d\n", iRet);
    }

    // Read Remote Output
    iRet = acs_ReadParamter(aSdkHandle, "Monitoring Data Group", "Remote Output", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Remote Output: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Remote Output) failed: %d\n", iRet);
    }

    // Read Temperature
    iRet = acs_ReadParamter(aSdkHandle, "Monitoring Data Group", "Temperature", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Temperature: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Temperature) failed: %d\n", iRet);
    }

    // Read Load Factor
    iRet = acs_ReadParamter(aSdkHandle, "Monitoring Data Group", "Load Factor", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Load Factor: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Load Factor) failed: %d\n", iRet);
    }

    // Read Operation State H
    iRet = acs_ReadParamter(aSdkHandle, "Monitoring Data Group", "Operation State H", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Operation State H: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Operation State H) failed: %d\n", iRet);
    }

    // Read Operation State L
    iRet = acs_ReadParamter(aSdkHandle, "Monitoring Data Group", "Operation State L", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Operation State L: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Operation State L) failed: %d\n", iRet);
    }

    // Read Minimum Position Setting Range
    iRet = acs_ReadParamter(aSdkHandle, "Monitoring Data Group", "Minimum Position Setting Range", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Minimum Position Setting Range: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Minimum Position Setting Range) failed: %d\n", iRet);
    }

    // Read Maximum Position Setting Range
    iRet = acs_ReadParamter(aSdkHandle, "Monitoring Data Group", "Maximum Position Setting Range", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Maximum Position Setting Range: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Maximum Position Setting Range) failed: %d\n", iRet);
    }
}

//-------------------------------------------------------------------------------
//① 설       명  : Input/Output Settings Group
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void testReadInputOutputSettingsGroup(void *aSdkHandle)
{
    const char *jsonOut = NULL;
    int iRet;

    // Read Pin Input Level
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Pin Input Level", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Pin Input Level: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Pin Input Level) failed: %d\n", iRet);
    }

    // Read Input1 Input Filter
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Input1 Input Filter", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Input1 Input Filter: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Input1 Input Filter) failed: %d\n", iRet);
    }

    // Read Input2 Input Filter
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Input2 Input Filter", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Input2 Input Filter: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Input2 Input Filter) failed: %d\n", iRet);
    }

    // Read Input3 Input Filter
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Input3 Input Filter", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Input3 Input Filter: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Input3 Input Filter) failed: %d\n", iRet);
    }

    // Read Input4 Input Filter
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Input4 Input Filter", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Input4 Input Filter: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Input4 Input Filter) failed: %d\n", iRet);
    }

    // Read Input5 Input Filter
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Input5 Input Filter", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Input5 Input Filter: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Input5 Input Filter) failed: %d\n", iRet);
    }

    // Read Input6 Input Filter
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Input6 Input Filter", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Input6 Input Filter: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Input6 Input Filter) failed: %d\n", iRet);
    }

    // Read Input7 Input Filter
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Input7 Input Filter", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Input7 Input Filter: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Input7 Input Filter) failed: %d\n", iRet);
    }

    // Read Input8 Input Filter
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Input8 Input Filter", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Input8 Input Filter: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Input8 Input Filter) failed: %d\n", iRet);
    }

    // Read Input9 Input Filter
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Input9 Input Filter", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Input9 Input Filter: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Input9 Input Filter) failed: %d\n", iRet);
    }

    // Read Assign Input1
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Assign Input1", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Assign Input1: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Assign Input1) failed: %d\n", iRet);
    }

    // Read Assign Input2
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Assign Input2", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Assign Input2: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Assign Input2) failed: %d\n", iRet);
    }

    // Read Assign Input3
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Assign Input3", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Assign Input3: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Assign Input3) failed: %d\n", iRet);
    }

    // Read Assign Input4
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Assign Input4", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Assign Input4: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Assign Input4) failed: %d\n", iRet);
    }

    // Read Assign Input5
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Assign Input5", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Assign Input5: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Assign Input5) failed: %d\n", iRet);
    }

    // Read Assign Input6
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Assign Input6", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Assign Input6: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Assign Input6) failed: %d\n", iRet);
    }

    // Read Assign Input7
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Assign Input7", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Assign Input7: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Assign Input7) failed: %d\n", iRet);
    }

    // Read Assign Input8
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Assign Input8", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Assign Input8: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Assign Input8) failed: %d\n", iRet);
    }

    // Read Assign Input9
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Assign Input9", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Assign Input9: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Assign Input9) failed: %d\n", iRet);
    }

    // Read Remote Assign Input1
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Remote Assign Input1", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Remote Assign Input1: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Remote Assign Input1) failed: %d\n", iRet);
    }

    // Read Remote Assign Input2
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Remote Assign Input2", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Remote Assign Input2: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Remote Assign Input2) failed: %d\n", iRet);
    }

    // Read Remote Assign Input3
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Remote Assign Input3", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Remote Assign Input3: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Remote Assign Input3) failed: %d\n", iRet);
    }

    // Read Remote Assign Input4
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Remote Assign Input4", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Remote Assign Input4: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Remote Assign Input4) failed: %d\n", iRet);
    }

    // Read Remote Assign Input5
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Remote Assign Input5", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Remote Assign Input5: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Remote Assign Input5) failed: %d\n", iRet);
    }

    // Read Remote Assign Input6
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Remote Assign Input6", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Remote Assign Input6: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Remote Assign Input6) failed: %d\n", iRet);
    }

    // Read Remote Assign Input7
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Remote Assign Input7", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Remote Assign Input7: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Remote Assign Input7) failed: %d\n", iRet);
    }

    // Read Remote Assign Input8
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Remote Assign Input8", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Remote Assign Input8: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Remote Assign Input8) failed: %d\n", iRet);
    }

    // Read Remote Input Command
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Remote Input Command", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Remote Input Command: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Remote Input Command) failed: %d\n", iRet);
    }

    // Read Pin Output Mask/Level
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Pin Output Mask/Level", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Pin Output Mask/Level: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Pin Output Mask/Level) failed: %d\n", iRet);
    }

    // Read Assign Output1
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Assign Output1", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Assign Output1: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Assign Output1) failed: %d\n", iRet);
    }

    // Read Assign Output2
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Assign Output2", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Assign Output2: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Assign Output2) failed: %d\n", iRet);
    }

    // Read Assign Output3
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Assign Output3", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Assign Output3: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Assign Output3) failed: %d\n", iRet);
    }

    // Read Assign Output4
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Assign Output4", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Assign Output4: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Assign Output4) failed: %d\n", iRet);
    }

    // Read Assign Output5
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Assign Output5", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Assign Output5: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Assign Output5) failed: %d\n", iRet);
    }

    // Read Assign Output6
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Assign Output6", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Assign Output6: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Assign Output6) failed: %d\n", iRet);
    }

    // Read Command User Output
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Command User Output", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Command User Output: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Command User Output) failed: %d\n", iRet);
    }

    // Read Remote Assign Output1
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Remote Assign Output1", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Remote Assign Output1: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Remote Assign Output1) failed: %d\n", iRet);
    }

    // Read Remote Assign Output2
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Remote Assign Output2", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Remote Assign Output2: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Remote Assign Output2) failed: %d\n", iRet);
    }

    // Read Remote Assign Output3
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Remote Assign Output3", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Remote Assign Output3: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Remote Assign Output3) failed: %d\n", iRet);
    }

    // Read Remote Assign Output4
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Remote Assign Output4", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Remote Assign Output4: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Remote Assign Output4) failed: %d\n", iRet);
    }

    // Read Remote Assign Output5
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Remote Assign Output5", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Remote Assign Output5: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Remote Assign Output5) failed: %d\n", iRet);
    }

    // Read Remote Assign Output6
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Remote Assign Output6", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Remote Assign Output6: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Remote Assign Output6) failed: %d\n", iRet);
    }

    // Read Remote Assign Output7
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Remote Assign Output7", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Remote Assign Output7: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Remote Assign Output7) failed: %d\n", iRet);
    }

    // Read Remote Assign Output8
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Remote Assign Output8", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Remote Assign Output8: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Remote Assign Output8) failed: %d\n", iRet);
    }

    // Read Remote Output Status
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Remote Output Status", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Remote Output Status: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Remote Output Status) failed: %d\n", iRet);
    }

    // Read Pin Output Status
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Pin Output Status", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Pin Output Status: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Pin Output Status) failed: %d\n", iRet);
    }

    // Read Pin Input Status
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Settings Group", "Pin Input Status", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Pin Input Status: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Pin Input Status) failed: %d\n", iRet);
    }
}


//-------------------------------------------------------------------------------
//① 설       명  : ORG Parameters Settings Group
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void testReadORGParametersSettingsGroup(void *aSdkHandle)
{
    const char *jsonOut = NULL;
    int iRet;

    // Read Home Search Max Speed
    iRet = acs_ReadParamter(aSdkHandle, "ORG Parameters Settings Group", "Home Search Max Speed", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Home Search Max Speed: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Home Search Max Speed) failed: %d\n", iRet);
    }

    // Read Home Search Min Speed
    iRet = acs_ReadParamter(aSdkHandle, "ORG Parameters Settings Group", "Home Search Min Speed", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Home Search Min Speed: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Home Search Min Speed) failed: %d\n", iRet);
    }

    // Read Home Search Acceleration Time
    iRet = acs_ReadParamter(aSdkHandle, "ORG Parameters Settings Group", "Home Search Acceleration Time", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Home Search Acceleration Time: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Home Search Acceleration Time) failed: %d\n", iRet);
    }

    // Read Home Search Deceleration Time
    iRet = acs_ReadParamter(aSdkHandle, "ORG Parameters Settings Group", "Home Search Deceleration Time", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Home Search Deceleration Time: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Home Search Deceleration Time) failed: %d\n", iRet);
    }

    // Read Home Search Direction
    iRet = acs_ReadParamter(aSdkHandle, "ORG Parameters Settings Group", "Home Search Direction", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Home Search Direction: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Home Search Direction) failed: %d\n", iRet);
    }

    // Read Home Search Offset
    iRet = acs_ReadParamter(aSdkHandle, "ORG Parameters Settings Group", "Home Search Offset", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Home Search Offset: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Home Search Offset) failed: %d\n", iRet);
    }

    // Read Home Search Position Set
    iRet = acs_ReadParamter(aSdkHandle, "ORG Parameters Settings Group", "Home Search Position Set", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Home Search Position Set: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Home Search Position Set) failed: %d\n", iRet);
    }

    // Read Home Search Level
    iRet = acs_ReadParamter(aSdkHandle, "ORG Parameters Settings Group", "Home Search Level", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Home Search Level: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Home Search Level) failed: %d\n", iRet);
    }

    // Read Home Search Torque
    iRet = acs_ReadParamter(aSdkHandle, "ORG Parameters Settings Group", "Home Search Torque", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Home Search Torque: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Home Search Torque) failed: %d\n", iRet);
    }

    // Read Home Search Command Type
    iRet = acs_ReadParamter(aSdkHandle, "ORG Parameters Settings Group", "Home Search Command Type", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Home Search Command Type: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Home Search Command Type) failed: %d\n", iRet);
    }

    // Read Home Search Complete
    iRet = acs_ReadParamter(aSdkHandle, "ORG Parameters Settings Group", "Home Search Complete", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Home Search Complete: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Home Search Complete) failed: %d\n", iRet);
    }
}


//-------------------------------------------------------------------------------
//① 설       명  : Operation Parameters Settings Group
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void testReadOPParmSettingGroup(void *aSdkHandle)
{
    const char *jsonOut = NULL;
    int iRet;

    // Read Start Speed1
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Start Speed1", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Start Speed1: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Start Speed1) failed: %d\n", iRet);
    }

    // Read Start Speed2
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Start Speed2", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Start Speed2: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Start Speed2) failed: %d\n", iRet);
    }

    // Read Start Speed3
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Start Speed3", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Start Speed3: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Start Speed3) failed: %d\n", iRet);
    }

    // Read Start Speed4
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Start Speed4", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Start Speed4: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Start Speed4) failed: %d\n", iRet);
    }

    // Read Start Speed5
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Start Speed5", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Start Speed5: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Start Speed5) failed: %d\n", iRet);
    }

    // Read Max Speed1
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Max Speed1", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Max Speed1: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Max Speed1) failed: %d\n", iRet);
    }

    // Read Max Speed2
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Max Speed2", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Max Speed2: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Max Speed2) failed: %d\n", iRet);
    }

    // Read Max Speed3
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Max Speed3", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Max Speed3: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Max Speed3) failed: %d\n", iRet);
    }

    // Read Max Speed4
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Max Speed4", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Max Speed4: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Max Speed4) failed: %d\n", iRet);
    }

    // Read Max Speed5
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Max Speed5", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Max Speed5: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Max Speed5) failed: %d\n", iRet);
    }

    // Read Delay Time1
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Delay Time1", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Delay Time1: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Delay Time1) failed: %d\n", iRet);
    }

    // Read Delay Time2
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Delay Time2", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Delay Time2: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Delay Time2) failed: %d\n", iRet);
    }

    // Read Delay Time3
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Delay Time3", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Delay Time3: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Delay Time3) failed: %d\n", iRet);
    }

    // Read Delay Time4
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Delay Time4", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Delay Time4: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Delay Time4) failed: %d\n", iRet);
    }

    // Read Delay Time5
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Delay Time5", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Delay Time5: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Delay Time5) failed: %d\n", iRet);
    }

    // Read Acceleration Time1
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Acceleration Time1", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Acceleration Time1: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Acceleration Time1) failed: %d\n", iRet);
    }

    // Read Acceleration Time2
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Acceleration Time2", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Acceleration Time2: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Acceleration Time2) failed: %d\n", iRet);
    }

    // Read Acceleration Time3
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Acceleration Time3", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Acceleration Time3: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Acceleration Time3) failed: %d\n", iRet);
    }

    // Read Acceleration Time4
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Acceleration Time4", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Acceleration Time4: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Acceleration Time4) failed: %d\n", iRet);
    }

    // Read Acceleration Time5
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Acceleration Time5", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Acceleration Time5: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Acceleration Time5) failed: %d\n", iRet);
    }

    // Read Deceleration Time1
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Deceleration Time1", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Deceleration Time1: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Deceleration Time1) failed: %d\n", iRet);
    }

    // Read Deceleration Time2
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Deceleration Time2", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Deceleration Time2: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Deceleration Time2) failed: %d\n", iRet);
    }

    // Read Deceleration Time3
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Deceleration Time3", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Deceleration Time3: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Deceleration Time3) failed: %d\n", iRet);
    }

    // Read Deceleration Time4
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Deceleration Time4", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Deceleration Time4: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Deceleration Time4) failed: %d\n", iRet);
    }

    // Read Deceleration Time5
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Deceleration Time5", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Deceleration Time5: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Deceleration Time5) failed: %d\n", iRet);
    }

    // Read S Curve Acc/Dec Time
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "S Curve Acc/Dec Time", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("S Curve Acc/Dec Time: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (S Curve Acc/Dec Time) failed: %d\n", iRet);
    }

    // Read Software Limit+
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Software Limit+", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Software Limit+: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Software Limit+) failed: %d\n", iRet);
    }

    // Read Software Limit-
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Software Limit-", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Software Limit-: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Software Limit-) failed: %d\n", iRet);
    }

    // Read On Time1
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "On Time1", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("On Time1: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (On Time1) failed: %d\n", iRet);
    }

    // Read On Time2
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "On Time2", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("On Time2: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (On Time2) failed: %d\n", iRet);
    }

    // Read On Time3
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "On Time3", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("On Time3: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (On Time3) failed: %d\n", iRet);
    }

    // Read On Time4
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "On Time4", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("On Time4: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (On Time4) failed: %d\n", iRet);
    }

    // Read On Time5
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "On Time5", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("On Time5: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (On Time5) failed: %d\n", iRet);
    }

    // Read Compare1 Mode
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Compare1 Mode", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Compare1 Mode: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Compare1 Mode) failed: %d\n", iRet);
    }

    // Read Compare1 Pulse Width
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Compare1 Pulse Width", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Compare1 Pulse Width: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Compare1 Pulse Width) failed: %d\n", iRet);
    }

    // Read Compare1 Period
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Compare1 Period", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Compare1 Period: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Compare1 Period) failed: %d\n", iRet);
    }

    // Read Compare1 Position
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Compare1 Position", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Compare1 Position: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Compare1 Position) failed: %d\n", iRet);
    }

    // Read Compare2 Mode
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Compare2 Mode", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Compare2 Mode: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Compare2 Mode) failed: %d\n", iRet);
    }

    // Read Compare2 Pulse Width
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Compare2 Pulse Width", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Compare2 Pulse Width: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Compare2 Pulse Width) failed: %d\n", iRet);
    }

    // Read Compare2 Period
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Compare2 Period", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Compare2 Period: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Compare2 Period) failed: %d\n", iRet);
    }

    // Read Compare2 Position
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Compare2 Position", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Compare2 Position: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Compare2 Position) failed: %d\n", iRet);
    }

    // Read Resolution
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Resolution", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Resolution: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Resolution) failed: %d\n", iRet);
    }

    // Read Speed Filter
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Speed Filter", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Speed Filter: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Speed Filter) failed: %d\n", iRet);
    }

    // Read Stop Current
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Stop Current", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Stop Current: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Stop Current) failed: %d\n", iRet);
    }

    // Read PI Gain
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "PI Gain", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("PI Gain: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (PI Gain) failed: %d\n", iRet);
    }

    // Read In-Position
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "In-Position", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("In-Position: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (In-Position) failed: %d\n", iRet);
    }

    // Read P GAIN
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "P GAIN", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("P GAIN: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (P GAIN) failed: %d\n", iRet);
    }

    // Read I GAIN
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "I GAIN", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("I GAIN: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (I GAIN) failed: %d\n", iRet);
    }

    // Read Operation Active Level
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Operation Active Level", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Operation Active Level: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Operation Active Level) failed: %d\n", iRet);
    }

    // Read Save Parameters
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Save Parameters", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Save Parameters: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Save Parameters) failed: %d\n", iRet);
    }

    // Read Reset Settings
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Reset Settings", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Reset Settings: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Reset Settings) failed: %d\n", iRet);
    }

    // Read Delete Program
    iRet = acs_ReadParamter(aSdkHandle, "Operation Parameters Settings Group", "Delete Program", &jsonOut);
    if (iRet == AC_OK)
    {
        printf("Delete Program: %s\n", jsonOut);
    }
    else
    {
        printf("acs_ReadParamter (Delete Program) failed: %d\n", iRet);
    }
}


//-------------------------------------------------------------------------------
//① 설       명  : Communication Group
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void testReadCommunicationGroup(void *aSdkHandle)
{
    const char *jsonOut = NULL;
    int iRet;

    // Read MAC Address0
    iRet = acs_ReadParamter(aSdkHandle, "Communication Group", "MAC Address0", &jsonOut);
    if (iRet == AC_OK)
        printf("MAC Address0: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (MAC Address0) failed: %d\n", iRet);

    // Read MAC Address1
    iRet = acs_ReadParamter(aSdkHandle, "Communication Group", "MAC Address1", &jsonOut);
    if (iRet == AC_OK)
        printf("MAC Address1: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (MAC Address1) failed: %d\n", iRet);

    // Read MAC Address2
    iRet = acs_ReadParamter(aSdkHandle, "Communication Group", "MAC Address2", &jsonOut);
    if (iRet == AC_OK)
        printf("MAC Address2: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (MAC Address2) failed: %d\n", iRet);

    // Read Set IP Address0
    iRet = acs_ReadParamter(aSdkHandle, "Communication Group", "Set IP Address0", &jsonOut);
    if (iRet == AC_OK)
        printf("Set IP Address0: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (Set IP Address0) failed: %d\n", iRet);

    // Read Set IP Address1
    iRet = acs_ReadParamter(aSdkHandle, "Communication Group", "Set IP Address1", &jsonOut);
    if (iRet == AC_OK)
        printf("Set IP Address1: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (Set IP Address1) failed: %d\n", iRet);

    // Read Set Subnet Mask0
    iRet = acs_ReadParamter(aSdkHandle, "Communication Group", "Set Subnet Mask0", &jsonOut);
    if (iRet == AC_OK)
        printf("Set Subnet Mask0: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (Set Subnet Mask0) failed: %d\n", iRet);

    // Read Set Subnet Mask1
    iRet = acs_ReadParamter(aSdkHandle, "Communication Group", "Set Subnet Mask1", &jsonOut);
    if (iRet == AC_OK)
        printf("Set Subnet Mask1: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (Set Subnet Mask1) failed: %d\n", iRet);

    // Read Set Gateway0
    iRet = acs_ReadParamter(aSdkHandle, "Communication Group", "Set Gateway0", &jsonOut);
    if (iRet == AC_OK)
        printf("Set Gateway0: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (Set Gateway0) failed: %d\n", iRet);

    // Read Set Gateway1
    iRet = acs_ReadParamter(aSdkHandle, "Communication Group", "Set Gateway1", &jsonOut);
    if (iRet == AC_OK)
        printf("Set Gateway1: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (Set Gateway1) failed: %d\n", iRet);

    // Read Set DNS Server0
    iRet = acs_ReadParamter(aSdkHandle, "Communication Group", "Set DNS Server0", &jsonOut);
    if (iRet == AC_OK)
        printf("Set DNS Server0: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (Set DNS Server0) failed: %d\n", iRet);

    // Read Set DNS Server1
    iRet = acs_ReadParamter(aSdkHandle, "Communication Group", "Set DNS Server1", &jsonOut);
    if (iRet == AC_OK)
        printf("Set DNS Server1: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (Set DNS Server1) failed: %d\n", iRet);

    // Read TCP Port Number
    iRet = acs_ReadParamter(aSdkHandle, "Communication Group", "TCP Port Number", &jsonOut);
    if (iRet == AC_OK)
        printf("TCP Port Number: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (TCP Port Number) failed: %d\n", iRet);

    // Read Current IP Address0
    iRet = acs_ReadParamter(aSdkHandle, "Communication Group", "Current IP Address0", &jsonOut);
    if (iRet == AC_OK)
        printf("Current IP Address0: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (Current IP Address0) failed: %d\n", iRet);

    // Read Current IP Address1
    iRet = acs_ReadParamter(aSdkHandle, "Communication Group", "Current IP Address1", &jsonOut);
    if (iRet == AC_OK)
        printf("Current IP Address1: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (Current IP Address1) failed: %d\n", iRet);

    // Read Current Subnet Mask0
    iRet = acs_ReadParamter(aSdkHandle, "Communication Group", "Current Subnet Mask0", &jsonOut);
    if (iRet == AC_OK)
        printf("Current Subnet Mask0: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (Current Subnet Mask0) failed: %d\n", iRet);

    // Read Current Subnet Mask1
    iRet = acs_ReadParamter(aSdkHandle, "Communication Group", "Current Subnet Mask1", &jsonOut);
    if (iRet == AC_OK)
        printf("Current Subnet Mask1: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (Current Subnet Mask1) failed: %d\n", iRet);

    // Read Current Gateway0
    iRet = acs_ReadParamter(aSdkHandle, "Communication Group", "Current Gateway0", &jsonOut);
    if (iRet == AC_OK)
        printf("Current Gateway0: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (Current Gateway0) failed: %d\n", iRet);

    // Read Current Gateway1
    iRet = acs_ReadParamter(aSdkHandle, "Communication Group", "Current Gateway1", &jsonOut);
    if (iRet == AC_OK)
        printf("Current Gateway1: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (Current Gateway1) failed: %d\n", iRet);

    // Read DHCP Lease remaining time
    iRet = acs_ReadParamter(aSdkHandle, "Communication Group", "DHCP Lease remaining time", &jsonOut);
    if (iRet == AC_OK)
        printf("DHCP Lease remaining time: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (DHCP Lease remaining time) failed: %d\n", iRet);
}

//-------------------------------------------------------------------------------
//① 설       명  : Bit Settings Group
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void testReadBitSettingsGroup(void *aSdkHandle)
{
    const char *jsonOut = NULL;
    int iRet;

    // Read Limit Stop Mode
    iRet = acs_ReadParamter(aSdkHandle, "Bit Settings Group", "Limit Stop Mode", &jsonOut);
    if (iRet == AC_OK)
        printf("Limit Stop Mode: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (Limit Stop Mode) failed: %d\n", iRet);

    // Read S Curve
    iRet = acs_ReadParamter(aSdkHandle, "Bit Settings Group", "S Curve", &jsonOut);
    if (iRet == AC_OK)
        printf("S Curve: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (S Curve) failed: %d\n", iRet);

    // Read Software Limit
    iRet = acs_ReadParamter(aSdkHandle, "Bit Settings Group", "Software Limit", &jsonOut);
    if (iRet == AC_OK)
        printf("Software Limit: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (Software Limit) failed: %d\n", iRet);

    // Read Power On Home Search Start
    iRet = acs_ReadParamter(aSdkHandle, "Bit Settings Group", "Power On Home Search Start", &jsonOut);
    if (iRet == AC_OK)
        printf("Power On Home Search Start: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (Power On Home Search Start) failed: %d\n", iRet);

    // Read Power On Program Start
    iRet = acs_ReadParamter(aSdkHandle, "Bit Settings Group", "Power On Program Start", &jsonOut);
    if (iRet == AC_OK)
        printf("Power On Program Start: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (Power On Program Start) failed: %d\n", iRet);

    // Read Stop Current Fix
    iRet = acs_ReadParamter(aSdkHandle, "Bit Settings Group", "Stop Current Fix", &jsonOut);
    if (iRet == AC_OK)
        printf("Stop Current Fix: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (Stop Current Fix) failed: %d\n", iRet);

    // Read Motor Dir
    iRet = acs_ReadParamter(aSdkHandle, "Bit Settings Group", "Motor Dir", &jsonOut);
    if (iRet == AC_OK)
        printf("Motor Dir: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (Motor Dir) failed: %d\n", iRet);

    // Read Output Mode (Alarm)
    iRet = acs_ReadParamter(aSdkHandle, "Bit Settings Group", "Output Mode(Alarm)", &jsonOut);
    if (iRet == AC_OK)
        printf("Output Mode (Alarm): %s\n", jsonOut);
    else
        printf("acs_ReadParamter (Output Mode(Alarm)) failed: %d\n", iRet);

    // Read ORG Signal Level
    iRet = acs_ReadParamter(aSdkHandle, "Bit Settings Group", "ORG Signal Level", &jsonOut);
    if (iRet == AC_OK)
        printf("ORG Signal Level: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (ORG Signal Level) failed: %d\n", iRet);

    // Read Limit Signal Level
    iRet = acs_ReadParamter(aSdkHandle, "Bit Settings Group", "Limit Signal Level", &jsonOut);
    if (iRet == AC_OK)
        printf("Limit Signal Level: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (Limit Signal Level) failed: %d\n", iRet);

    // Read Input1–9 Signal Levels
    for (int ch = 1; ch <= 9; ++ch)
    {
        char key[32];
        sprintf_s(key, sizeof(key), "Input%d Signal Level", ch);
        iRet = acs_ReadParamter(aSdkHandle, "Bit Settings Group", key, &jsonOut);
        if (iRet == AC_OK)
            printf("%s: %s\n", key, jsonOut);
        else
            printf("acs_ReadParamter (%s) failed: %d\n", key, iRet);
    }

    // Read Remote Input1–8 Commands
    for (int ch = 1; ch <= 8; ++ch)
    {
        char key[32];
        sprintf_s(key, sizeof(key), "Remote Input%d Command", ch);
        iRet = acs_ReadParamter(aSdkHandle, "Bit Settings Group", key, &jsonOut);
        if (iRet == AC_OK)
            printf("%s: %s\n", key, jsonOut);
        else
            printf("acs_ReadParamter (%s) failed: %d\n", key, iRet);
    }

    // Read Output1–6 Signal Levels and Bit Mask Sets
    for (int ch = 1; ch <= 6; ++ch)
    {
        char key1[32], key2[32];
        sprintf_s(key1, sizeof(key1), "Output%d Signal Level", ch);
        sprintf_s(key2, sizeof(key2), "Output%d Bit Mask Set", ch);

        iRet = acs_ReadParamter(aSdkHandle, "Bit Settings Group", key1, &jsonOut);
        if (iRet == AC_OK)
            printf("%s: %s\n", key1, jsonOut);
        else
            printf("acs_ReadParamter (%s) failed: %d\n", key1, iRet);

        iRet = acs_ReadParamter(aSdkHandle, "Bit Settings Group", key2, &jsonOut);
        if (iRet == AC_OK)
            printf("%s: %s\n", key2, jsonOut);
        else
            printf("acs_ReadParamter (%s) failed: %d\n", key2, iRet);
    }

    // Read User1–6 Outputs
    for (int ch = 1; ch <= 6; ++ch)
    {
        char key[32];
        sprintf_s(key, sizeof(key), "User%d Output", ch);
        iRet = acs_ReadParamter(aSdkHandle, "Bit Settings Group", key, &jsonOut);
        if (iRet == AC_OK)
            printf("%s: %s\n", key, jsonOut);
        else
            printf("acs_ReadParamter (%s) failed: %d\n", key, iRet);
    }

    // Read Brake Off and Servo On
    iRet = acs_ReadParamter(aSdkHandle, "Bit Settings Group", "Brake Off", &jsonOut);
    if (iRet == AC_OK)
        printf("Brake Off: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (Brake Off) failed: %d\n", iRet);

    iRet = acs_ReadParamter(aSdkHandle, "Bit Settings Group", "Servo On", &jsonOut);
    if (iRet == AC_OK)
        printf("Servo On: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (Servo On) failed: %d\n", iRet);
}

//-------------------------------------------------------------------------------
//① 설       명  : BInput/Output Status Group
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void testReadInOutStatusGroup(void *aSdkHandle)
{
    const char *jsonOut = NULL;
    int iRet;

    // Read ORG
    iRet = acs_ReadParamter(aSdkHandle, "Input/Output Status Group", "ORG", &jsonOut);
    if (iRet == AC_OK)
        printf("ORG: %s\n", jsonOut);
    else
        printf("acs_ReadParamter (ORG) failed: %d\n", iRet);

    // Read Limit+ and Limit-
    for (const char *key : {"Limit+", "Limit-"})
    {
        iRet = acs_ReadParamter(aSdkHandle, "Input/Output Status Group", key, &jsonOut);
        if (iRet == AC_OK)
            printf("%s: %s\n", key, jsonOut);
        else
            printf("acs_ReadParamter (%s) failed: %d\n", key, iRet);
    }

    // Read Inputs 1–9
    for (int ch = 1; ch <= 9; ++ch)
    {
        char key[16];
        sprintf_s(key, sizeof(key), "Input%d", ch);
        iRet = acs_ReadParamter(aSdkHandle, "Input/Output Status Group", key, &jsonOut);
        if (iRet == AC_OK)
            printf("%s: %s\n", key, jsonOut);
        else
            printf("acs_ReadParamter (%s) failed: %d\n", key, iRet);
    }

    // Read Outputs 1–6
    for (int ch = 1; ch <= 6; ++ch)
    {
        char key[16];
        sprintf_s(key, sizeof(key), "Output%d", ch);
        iRet = acs_ReadParamter(aSdkHandle, "Input/Output Status Group", key, &jsonOut);
        if (iRet == AC_OK)
            printf("%s: %s\n", key, jsonOut);
        else
            printf("acs_ReadParamter (%s) failed: %d\n", key, iRet);
    }

    // Read User Inputs 1–9
    for (int ch = 1; ch <= 9; ++ch)
    {
        char key[20];
        sprintf_s(key, sizeof(key), "User Input%d", ch);
        iRet = acs_ReadParamter(aSdkHandle, "Input/Output Status Group", key, &jsonOut);
        if (iRet == AC_OK)
            printf("%s: %s\n", key, jsonOut);
        else
            printf("acs_ReadParamter (%s) failed: %d\n", key, iRet);
    }

    // Read Remote Outputs 1–8
    for (int ch = 1; ch <= 8; ++ch)
    {
        char key[20];
        sprintf_s(key, sizeof(key), "Remote Output%d", ch);
        iRet = acs_ReadParamter(aSdkHandle, "Input/Output Status Group", key, &jsonOut);
        if (iRet == AC_OK)
            printf("%s: %s\n", key, jsonOut);
        else
            printf("acs_ReadParamter (%s) failed: %d\n", key, iRet);
    }

    // Read special outputs
    for (const char *key : {"Servo On Output", "Alarm Output", "In-position Output", "Compare1 Output",
                            "Compare2 Output", "Warning Output", "Brake Output"})
    {
        iRet = acs_ReadParamter(aSdkHandle, "Input/Output Status Group", key, &jsonOut);
        if (iRet == AC_OK)
            printf("%s: %s\n", key, jsonOut);
        else
            printf("acs_ReadParamter (%s) failed: %d\n", key, iRet);
    }
}



//-------------------------------------------------------------------------------
//① 설       명  : Information
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void TestReadInformation(void *aSdkHandle)
{
    // prepare parameter list
    std::vector<Parameter> params = {{"Information", "Driver SW Version", "R", 0},
                                     {"Information", "Controller SW Version", "R", 0},
                                     {"Information", "Model", "R", 0}};

    const char *jsonOut = nullptr;
    int iRet;

    for (auto &p : params)
    {
        // read if "R" or "RW"
        if (strcmp(p.rw, "R") == 0 || strcmp(p.rw, "RW") == 0)
        {
            iRet = acs_ReadParamter(aSdkHandle, p.category.c_str(), p.parameterName.c_str(), &jsonOut);
            if (iRet == AC_OK)
                printf("Read %s: %s\n", p.parameterName.c_str(), jsonOut);
            else
                printf("Read %s failed: %d\n", p.parameterName.c_str(), iRet);
        }
    }
}


//-------------------------------------------------------------------------------
//① 설       명  : Operation Control Group
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void TestReadWriteOperationControlGroup(void *aSdkHandle)
{
    // prepare parameter list
    std::vector<Parameter> params = {{"Operation Control Group", "Servo On/Off", "RW", 1},
                                     {"Operation Control Group", "Start Speed", "RW", 10},
                                     {"Operation Control Group", "Max Speed", "RW", 100},
                                     {"Operation Control Group", "Accel Time", "RW", 10},
                                     {"Operation Control Group", "Decel Time", "RW", 10},
                                     {"Operation Control Group", "Set Position", "RW", 1000},
                                     {"Operation Control Group", "Program Step", "RW", 1},
                                     {"Operation Control Group", "Home Search Method", "RW", 0},
                                     {"Operation Control Group", "Command", "W", 21}};

    const char *jsonOut = nullptr;
    int iRet;

    for (auto &p : params)
    {
        // write if "W" or "RW"
        if (strcmp(p.rw, "W") == 0 || strcmp(p.rw, "RW") == 0)
        {
            iRet = acs_WriteParamter(aSdkHandle, p.category.c_str(), p.parameterName.c_str(), p.value, &jsonOut);
            if (iRet == AC_OK)
                printf("Write %s: %s\n", p.parameterName.c_str(), jsonOut);
            else
                printf("Write %s failed: %d\n", p.parameterName.c_str(), iRet);
        }

        // read if "R" or "RW"
        if (strcmp(p.rw, "R") == 0 || strcmp(p.rw, "RW") == 0)
        {
            iRet = acs_ReadParamter(aSdkHandle, p.category.c_str(), p.parameterName.c_str(), &jsonOut);
            if (iRet == AC_OK)
                printf("Read  %s: %s\n", p.parameterName.c_str(), jsonOut);
            else
                printf("Read  %s failed: %d\n", p.parameterName.c_str(), iRet);
        }
    }
}


//-------------------------------------------------------------------------------
//① 설       명  : Monitoring Data Group
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void TestReadMonitoringDataGroup(void *aSdkHandle)
{
    // 파라미터 목록 초기화
    std::vector<Parameter> params = {{"Monitoring Data Group", "Running Mode", "R", 0},
                                     {"Monitoring Data Group", "Logic Position", "R", 0},
                                     {"Monitoring Data Group", "Real Position", "R", 0},
                                     {"Monitoring Data Group", "Logic Speed", "R", 0},
                                     {"Monitoring Data Group", "Real Speed", "R", 0},
                                     {"Monitoring Data Group", "Logic Rotation Speed", "R", 0},
                                     {"Monitoring Data Group", "Real Rotation Speed", "R", 0},
                                     {"Monitoring Data Group", "Program Step", "R", 0},
                                     {"Monitoring Data Group", "Alarm", "R", 0},
                                     {"Monitoring Data Group", "Warning", "R", 0},
                                     {"Monitoring Data Group", "Pin Input Status", "R", 0},
                                     {"Monitoring Data Group", "Pin Output Status", "R", 0},
                                     {"Monitoring Data Group", "Digital Input Status1", "R", 0},
                                     {"Monitoring Data Group", "Digital Input Status2", "R", 0},
                                     {"Monitoring Data Group", "Digital Input Status3", "R", 0},
                                     {"Monitoring Data Group", "Remote Output", "R", 0},
                                     {"Monitoring Data Group", "Temperature", "R", 0},
                                     {"Monitoring Data Group", "Load Factor", "R", 0},
                                     {"Monitoring Data Group", "Operation State H", "R", 0},
                                     {"Monitoring Data Group", "Operation State L", "R", 0},
                                     {"Monitoring Data Group", "Minimum Position Setting Range", "R", 0},
                                     {"Monitoring Data Group", "Maximum Position Setting Range", "R", 0}};

    // 읽기 수행
    const char *jsonOut = nullptr;
    int iRet;

    for (auto &p : params)
    {
        iRet = acs_ReadParamter(aSdkHandle, p.category.c_str(), p.parameterName.c_str(), &jsonOut);
        if (iRet == AC_OK)
            printf("Read %s: %s\n", p.parameterName.c_str(), jsonOut);
        else
            printf("Read %s failed: %d\n", p.parameterName.c_str(), iRet);
    }
}


//-------------------------------------------------------------------------------
//① 설       명  : Input/Output Settings Group
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void TestReadWriteInputOutputSettingsGroup(void *aSdkHandle)
{
    // prepare parameter list
    std::vector<Parameter> params = {{"Input/Output Settings Group", "Pin Input Level", "RW", 2047},
                                     {"Input/Output Settings Group", "Input1 Input Filter", "RW", 0},
                                     {"Input/Output Settings Group", "Input2 Input Filter", "RW", 0},
                                     {"Input/Output Settings Group", "Input3 Input Filter", "RW", 0},
                                     {"Input/Output Settings Group", "Input4 Input Filter", "RW", 0},
                                     {"Input/Output Settings Group", "Input5 Input Filter", "RW", 0},
                                     {"Input/Output Settings Group", "Input6 Input Filter", "RW", 0},
                                     {"Input/Output Settings Group", "Input7 Input Filter", "RW", 0},
                                     {"Input/Output Settings Group", "Input8 Input Filter", "RW", 0},
                                     {"Input/Output Settings Group", "Input9 Input Filter", "RW", 0},
                                     {"Input/Output Settings Group", "Assign Input1", "RW", 0},
                                     {"Input/Output Settings Group", "Assign Input2", "RW", 0},
                                     {"Input/Output Settings Group", "Assign Input3", "RW", 0},
                                     {"Input/Output Settings Group", "Assign Input4", "RW", 0},
                                     {"Input/Output Settings Group", "Assign Input5", "RW", 0},
                                     {"Input/Output Settings Group", "Assign Input6", "RW", 0},
                                     {"Input/Output Settings Group", "Assign Input7", "RW", 0},
                                     {"Input/Output Settings Group", "Assign Input8", "RW", 0},
                                     {"Input/Output Settings Group", "Assign Input9", "RW", 0},
                                     {"Input/Output Settings Group", "Remote Assign Input1", "RW", 0},
                                     {"Input/Output Settings Group", "Remote Assign Input2", "RW", 0},
                                     {"Input/Output Settings Group", "Remote Assign Input3", "RW", 0},
                                     {"Input/Output Settings Group", "Remote Assign Input4", "RW", 0},
                                     {"Input/Output Settings Group", "Remote Assign Input5", "RW", 0},
                                     {"Input/Output Settings Group", "Remote Assign Input6", "RW", 0},
                                     {"Input/Output Settings Group", "Remote Assign Input7", "RW", 0},
                                     {"Input/Output Settings Group", "Remote Assign Input8", "RW", 0},
                                     {"Input/Output Settings Group", "Remote Input Command", "RW", 255},
                                     {"Input/Output Settings Group", "Pin Output Mask/Level", "RW", 63},
                                     {"Input/Output Settings Group", "Assign Output1", "RW", 0},
                                     {"Input/Output Settings Group", "Assign Output2", "RW", 0},
                                     {"Input/Output Settings Group", "Assign Output3", "RW", 0},
                                     {"Input/Output Settings Group", "Assign Output4", "RW", 0},
                                     {"Input/Output Settings Group", "Assign Output5", "RW", 0},
                                     {"Input/Output Settings Group", "Assign Output6", "RW", 0},
                                     {"Input/Output Settings Group", "Command User Output", "RW", 63},
                                     {"Input/Output Settings Group", "Remote Assign Output1", "RW", 0},
                                     {"Input/Output Settings Group", "Remote Assign Output2", "RW", 0},
                                     {"Input/Output Settings Group", "Remote Assign Output3", "RW", 0},
                                     {"Input/Output Settings Group", "Remote Assign Output4", "RW", 0},
                                     {"Input/Output Settings Group", "Remote Assign Output5", "RW", 0},
                                     {"Input/Output Settings Group", "Remote Assign Output6", "RW", 0},
                                     {"Input/Output Settings Group", "Remote Assign Output7", "RW", 0},
                                     {"Input/Output Settings Group", "Remote Assign Output8", "RW", 0},
                                     {"Input/Output Settings Group", "Remote Output Status", "R", 0},
                                     {"Input/Output Settings Group", "Pin Output Status", "R", 0},
                                     {"Input/Output Settings Group", "Pin Input Status", "R", 0}};

    const char *jsonOut = nullptr;
    int iRet;

    for (auto &p : params)
    {
        // write if "W" or "RW"
        if (strcmp(p.rw, "W") == 0 || strcmp(p.rw, "RW") == 0)
        {
            iRet = acs_WriteParamter(aSdkHandle, p.category.c_str(), p.parameterName.c_str(), p.value, &jsonOut);
            if (iRet == AC_OK)
                printf("Write %s: %s\n", p.parameterName.c_str(), jsonOut);
            else
                printf("Write %s failed: %d\n", p.parameterName.c_str(), iRet);
        }

        // read if "R" or "RW"
        if (strcmp(p.rw, "R") == 0 || strcmp(p.rw, "RW") == 0)
        {
            iRet = acs_ReadParamter(aSdkHandle, p.category.c_str(), p.parameterName.c_str(), &jsonOut);
            if (iRet == AC_OK)
                printf("Read  %s: %s\n", p.parameterName.c_str(), jsonOut);
            else
                printf("Read  %s failed: %d\n", p.parameterName.c_str(), iRet);
        }
    }
}


//-------------------------------------------------------------------------------
//① 설       명  : Communication Group
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void TestReadWriteCommunicationGroup(void *aSdkHandle)
{
    // prepare parameter list
    std::vector<Parameter> params = {{"Communication Group", "MAC Address0", "R", 0},
                                     {"Communication Group", "MAC Address1", "R", 0},
                                     {"Communication Group", "MAC Address2", "R", 0},
                                     {"Communication Group", "Set IP Address0", "RW", 49320},
                                     {"Communication Group", "Set IP Address1", "RW", 1},
                                     {"Communication Group", "Set Subnet Mask0", "RW", 65535},
                                     {"Communication Group", "Set Subnet Mask1", "RW", 255},
                                     {"Communication Group", "Set Gateway0", "RW", 49320},
                                     {"Communication Group", "Set Gateway1", "RW", 1},
                                     {"Communication Group", "Set DNS Server0", "RW", 2048},
                                     {"Communication Group", "Set DNS Server1", "RW", 2048},
                                     {"Communication Group", "TCP Port Number", "RW", 502},
                                     {"Communication Group", "Current IP Address0", "R", 0},
                                     {"Communication Group", "Current IP Address1", "R", 0},
                                     {"Communication Group", "Current Subnet Mask0", "R", 0},
                                     {"Communication Group", "Current Subnet Mask1", "R", 0},
                                     {"Communication Group", "Current Gateway0", "R", 0},
                                     {"Communication Group", "Current Gateway1", "R", 0},
                                     {"Communication Group", "DHCP Lease remaining time", "R", 0},
                                     {"Communication Group", "Save Current Network", "W", 21845}};

    const char *jsonOut = nullptr;
    int iRet;

    for (auto &p : params)
    {
        // write if "W" or "RW"
        if (strcmp(p.rw, "W") == 0 || strcmp(p.rw, "RW") == 0)
        {
            iRet = acs_WriteParamter(aSdkHandle, p.category.c_str(), p.parameterName.c_str(), p.value, &jsonOut);
            if (iRet == AC_OK)
                printf("Write %s: %s\n", p.parameterName.c_str(), jsonOut);
            else
                printf("Write %s failed: %d\n", p.parameterName.c_str(), iRet);
        }

        // read if "R" or "RW"
        if (strcmp(p.rw, "R") == 0 || strcmp(p.rw, "RW") == 0)
        {
            iRet = acs_ReadParamter(aSdkHandle, p.category.c_str(), p.parameterName.c_str(), &jsonOut);
            if (iRet == AC_OK)
                printf("Read  %s: %s\n", p.parameterName.c_str(), jsonOut);
            else
                printf("Read  %s failed: %d\n", p.parameterName.c_str(), iRet);
        }
    }
}


//-------------------------------------------------------------------------------
//① 설       명  : Bit Settings Group
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void TestReadWriteBitSettingsGroup(void *aSdkHandle)
{
    // prepare parameter list
    std::vector<Parameter> params = {{"Bit Settings Group", "Limit Stop Mode", "RW", 0},
                                     {"Bit Settings Group", "S Curve", "RW", 0},
                                     {"Bit Settings Group", "Software Limit", "RW", 0},
                                     {"Bit Settings Group", "Power On Home Search Start", "RW", 0},
                                     {"Bit Settings Group", "Power On Program Start", "RW", 0},
                                     {"Bit Settings Group", "Stop Current Fix", "RW", 0},
                                     {"Bit Settings Group", "Motor Dir", "RW", 0},
                                     {"Bit Settings Group", "Output Mode(Alarm)", "RW", 0},
                                     {"Bit Settings Group", "ORG Signal Level", "RW", 0},
                                     {"Bit Settings Group", "Limit Signal Level", "RW", 0},
                                     {"Bit Settings Group", "Input1 Signal Level", "RW", 0},
                                     {"Bit Settings Group", "Input2 Signal Level", "RW", 0},
                                     {"Bit Settings Group", "Input3 Signal Level", "RW", 0},
                                     {"Bit Settings Group", "Input4 Signal Level", "RW", 0},
                                     {"Bit Settings Group", "Input5 Signal Level", "RW", 0},
                                     {"Bit Settings Group", "Input6 Signal Level", "RW", 0},
                                     {"Bit Settings Group", "Input7 Signal Level", "RW", 0},
                                     {"Bit Settings Group", "Input8 Signal Level", "RW", 0},
                                     {"Bit Settings Group", "Input9 Signal Level", "RW", 0},
                                     {"Bit Settings Group", "Remote Input1 Command", "RW", 0},
                                     {"Bit Settings Group", "Remote Input2 Command", "RW", 0},
                                     {"Bit Settings Group", "Remote Input3 Command", "RW", 0},
                                     {"Bit Settings Group", "Remote Input4 Command", "RW", 0},
                                     {"Bit Settings Group", "Remote Input5 Command", "RW", 0},
                                     {"Bit Settings Group", "Remote Input6 Command", "RW", 0},
                                     {"Bit Settings Group", "Remote Input7 Command", "RW", 0},
                                     {"Bit Settings Group", "Remote Input8 Command", "RW", 0},
                                     {"Bit Settings Group", "Output1 Signal Level", "RW", 0},
                                     {"Bit Settings Group", "Output2 Signal Level", "RW", 0},
                                     {"Bit Settings Group", "Output3 Signal Level", "RW", 0},
                                     {"Bit Settings Group", "Output4 Signal Level", "RW", 0},
                                     {"Bit Settings Group", "Output5 Signal Level", "RW", 0},
                                     {"Bit Settings Group", "Output6 Signal Level", "RW", 0},
                                     {"Bit Settings Group", "Output1 Bit Mask Set", "RW", 0},
                                     {"Bit Settings Group", "Output2 Bit Mask Set", "RW", 0},
                                     {"Bit Settings Group", "Output3 Bit Mask Set", "RW", 0},
                                     {"Bit Settings Group", "Output4 Bit Mask Set", "RW", 0},
                                     {"Bit Settings Group", "Output5 Bit Mask Set", "RW", 0},
                                     {"Bit Settings Group", "Output6 Bit Mask Set", "RW", 0},
                                     {"Bit Settings Group", "User1 Output", "RW", 0},
                                     {"Bit Settings Group", "User2 Output", "RW", 0},
                                     {"Bit Settings Group", "User3 Output", "RW", 0},
                                     {"Bit Settings Group", "User4 Output", "RW", 0},
                                     {"Bit Settings Group", "User5 Output", "RW", 0},
                                     {"Bit Settings Group", "User6 Output", "RW", 0},
                                     {"Bit Settings Group", "Brake Off", "RW", 0},
                                     {"Bit Settings Group", "Servo On", "RW", 0}};

    const char *jsonOut = nullptr;
    int iRet;

    for (auto &p : params)
    {
        // write if "W" or "RW"
        if (strcmp(p.rw, "W") == 0 || strcmp(p.rw, "RW") == 0)
        {
            iRet = acs_WriteParamter(aSdkHandle, p.category.c_str(), p.parameterName.c_str(), p.value, &jsonOut);
            if (iRet == AC_OK)
                printf("Write %s: %s\n", p.parameterName.c_str(), jsonOut);
            else
                printf("Write %s failed: %d\n", p.parameterName.c_str(), iRet);
        }

        // read if "R" or "RW"
        if (strcmp(p.rw, "R") == 0 || strcmp(p.rw, "RW") == 0)
        {
            iRet = acs_ReadParamter(aSdkHandle, p.category.c_str(), p.parameterName.c_str(), &jsonOut);
            if (iRet == AC_OK)
                printf("Read  %s: %s\n", p.parameterName.c_str(), jsonOut);
            else
                printf("Read  %s failed: %d\n", p.parameterName.c_str(), iRet);
        }
    }
}


//-------------------------------------------------------------------------------
//① 설       명  : ORGParameters Settings Group 
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void TestReadWriteORGParametersSettingsGroup(void *aSdkHandle)
{
    // prepare parameter list
    std::vector<Parameter> params = {{"ORG Parameters Settings Group", "Home Search Max Speed", "RW", 1000},
                                     {"ORG Parameters Settings Group", "Home Search Min Speed", "RW", 100},
                                     {"ORG Parameters Settings Group", "Home Search Acceleration Time", "RW", 100},
                                     {"ORG Parameters Settings Group", "Home Search Deceleration Time", "RW", 100},
                                     {"ORG Parameters Settings Group", "Home Search Direction", "RW", 0},
                                     {"ORG Parameters Settings Group", "Home Search Offset", "RW", 0},
                                     {"ORG Parameters Settings Group", "Home Search Position Set", "RW", 0},
                                     {"ORG Parameters Settings Group", "Home Search Level", "RW", 0},
                                     {"ORG Parameters Settings Group", "Home Search Torque", "RW", 20},
                                     {"ORG Parameters Settings Group", "Home Search Command Type", "RW", 0},
                                     {"ORG Parameters Settings Group", "Home Search Complete", "RW", 0}};

    const char *jsonOut = nullptr;
    int iRet;

    for (auto &p : params)
    {
        // write if "W" or "RW"
        if (strcmp(p.rw, "W") == 0 || strcmp(p.rw, "RW") == 0)
        {
            iRet = acs_WriteParamter(aSdkHandle, p.category.c_str(), p.parameterName.c_str(), p.value, &jsonOut);
            if (iRet == AC_OK)
                printf("Write %s: %s\n", p.parameterName.c_str(), jsonOut);
            else
                printf("Write %s failed: %d\n", p.parameterName.c_str(), iRet);
        }

        // read if "R" or "RW"
        if (strcmp(p.rw, "R") == 0 || strcmp(p.rw, "RW") == 0)
        {
            iRet = acs_ReadParamter(aSdkHandle, p.category.c_str(), p.parameterName.c_str(), &jsonOut);
            if (iRet == AC_OK)
                printf("Read  %s: %s\n", p.parameterName.c_str(), jsonOut);
            else
                printf("Read  %s failed: %d\n", p.parameterName.c_str(), iRet);
        }
    }
}


//-------------------------------------------------------------------------------
//① 설       명  : Operation Parameters Settings Group
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void TestReadWriteOperationParametersSettingsGroup(void *aSdkHandle)
{
    // prepare parameter list
    std::vector<Parameter> params = {{"Operation Parameters Settings Group", "Start Speed1", "RW", 1000},
                                     {"Operation Parameters Settings Group", "Start Speed2", "RW", 1000},
                                     {"Operation Parameters Settings Group", "Start Speed3", "RW", 1000},
                                     {"Operation Parameters Settings Group", "Start Speed4", "RW", 1000},
                                     {"Operation Parameters Settings Group", "Start Speed5", "RW", 1000},
                                     {"Operation Parameters Settings Group", "Max Speed1", "RW", 5000},
                                     {"Operation Parameters Settings Group", "Max Speed2", "RW", 5000},
                                     {"Operation Parameters Settings Group", "Max Speed3", "RW", 5000},
                                     {"Operation Parameters Settings Group", "Max Speed4", "RW", 5000},
                                     {"Operation Parameters Settings Group", "Max Speed5", "RW", 5000},
                                     {"Operation Parameters Settings Group", "Delay Time1", "RW", 50},
                                     {"Operation Parameters Settings Group", "Delay Time2", "RW", 50},
                                     {"Operation Parameters Settings Group", "Delay Time3", "RW", 50},
                                     {"Operation Parameters Settings Group", "Delay Time4", "RW", 50},
                                     {"Operation Parameters Settings Group", "Delay Time5", "RW", 50},
                                     {"Operation Parameters Settings Group", "Acceleration Time1", "RW", 200},
                                     {"Operation Parameters Settings Group", "Acceleration Time2", "RW", 200},
                                     {"Operation Parameters Settings Group", "Acceleration Time3", "RW", 200},
                                     {"Operation Parameters Settings Group", "Acceleration Time4", "RW", 200},
                                     {"Operation Parameters Settings Group", "Acceleration Time5", "RW", 200},
                                     {"Operation Parameters Settings Group", "Deceleration Time1", "RW", 200},
                                     {"Operation Parameters Settings Group", "Deceleration Time2", "RW", 200},
                                     {"Operation Parameters Settings Group", "Deceleration Time3", "RW", 200},
                                     {"Operation Parameters Settings Group", "Deceleration Time4", "RW", 200},
                                     {"Operation Parameters Settings Group", "Deceleration Time5", "RW", 200},
                                     {"Operation Parameters Settings Group", "S Curve Acc/Dec Time", "RW", 100},
                                     {"Operation Parameters Settings Group", "Software Limit+", "RW", 99999},
                                     {"Operation Parameters Settings Group", "Software Limit-", "RW", -99999},
                                     {"Operation Parameters Settings Group", "On Time1", "RW", 10},
                                     {"Operation Parameters Settings Group", "On Time2", "RW", 10},
                                     {"Operation Parameters Settings Group", "On Time3", "RW", 10},
                                     {"Operation Parameters Settings Group", "On Time4", "RW", 10},
                                     {"Operation Parameters Settings Group", "On Time5", "RW", 10},
                                     {"Operation Parameters Settings Group", "Compare1 Mode", "RW", 0},
                                     {"Operation Parameters Settings Group", "Compare1 Pulse Width", "RW", 50},
                                     {"Operation Parameters Settings Group", "Compare1 Period", "RW", 100},
                                     {"Operation Parameters Settings Group", "Compare1 Position", "RW", 0},
                                     {"Operation Parameters Settings Group", "Compare2 Mode", "RW", 0},
                                     {"Operation Parameters Settings Group", "Compare2 Pulse Width", "RW", 50},
                                     {"Operation Parameters Settings Group", "Compare2 Period", "RW", 100},
                                     {"Operation Parameters Settings Group", "Compare2 Position", "RW", 0},
                                     {"Operation Parameters Settings Group", "Resolution", "RW", 500},
                                     {"Operation Parameters Settings Group", "Speed Filter", "RW", 0},
                                     {"Operation Parameters Settings Group", "Stop Current", "RW", 20},
                                     {"Operation Parameters Settings Group", "PI Gain", "RW", 0},
                                     {"Operation Parameters Settings Group", "In-Position", "RW", 0},
                                     {"Operation Parameters Settings Group", "P GAIN", "RW", 0},
                                     {"Operation Parameters Settings Group", "I GAIN", "RW", 0},
                                     {"Operation Parameters Settings Group", "Operation Active Level", "RW", 0},
                                     {"Operation Parameters Settings Group", "Save Parameters", "W", 1},
                                     {"Operation Parameters Settings Group", "Reset Settings", "W", 61166},
                                     {"Operation Parameters Settings Group", "Delete Program", "W", 61166}};

    const char *jsonOut = nullptr;
    int iRet;

    for (auto &p : params)
    {
        // write if "W" or "RW"
        if (strcmp(p.rw, "W") == 0 || strcmp(p.rw, "RW") == 0)
        {
            iRet = acs_WriteParamter(aSdkHandle, p.category.c_str(), p.parameterName.c_str(), p.value, &jsonOut);
            if (iRet == AC_OK)
                printf("Write %s: %s\n", p.parameterName.c_str(), jsonOut);
            else
                printf("Write %s failed: %d\n", p.parameterName.c_str(), iRet);
        }

        // read if "R" or "RW"
        if (strcmp(p.rw, "R") == 0 || strcmp(p.rw, "RW") == 0)
        {
            iRet = acs_ReadParamter(aSdkHandle, p.category.c_str(), p.parameterName.c_str(), &jsonOut);
            if (iRet == AC_OK)
                printf("Read  %s: %s\n", p.parameterName.c_str(), jsonOut);
            else
                printf("Read  %s failed: %d\n", p.parameterName.c_str(), iRet);
        }
    }
}


//-------------------------------------------------------------------------------
//① 설       명  : Input/Output Status Group
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void TestReadWriteInputOutputStatusGroup(void *aSdkHandle)
{
    // prepare parameter list
    std::vector<Parameter> params = {{"Input/Output Status Group", "ORG", "R", 0},
                                     {"Input/Output Status Group", "Limit+", "R", 0},
                                     {"Input/Output Status Group", "Limit-", "R", 0},
                                     {"Input/Output Status Group", "Input1", "R", 0},
                                     {"Input/Output Status Group", "Input2", "R", 0},
                                     {"Input/Output Status Group", "Input3", "R", 0},
                                     {"Input/Output Status Group", "Input4", "R", 0},
                                     {"Input/Output Status Group", "Input5", "R", 0},
                                     {"Input/Output Status Group", "Input6", "R", 0},
                                     {"Input/Output Status Group", "Input7", "R", 0},
                                     {"Input/Output Status Group", "Input8", "R", 0},
                                     {"Input/Output Status Group", "Input9", "R", 0},
                                     {"Input/Output Status Group", "Output1", "R", 0},
                                     {"Input/Output Status Group", "Output2", "R", 0},
                                     {"Input/Output Status Group", "Output3", "R", 0},
                                     {"Input/Output Status Group", "Output4", "R", 0},
                                     {"Input/Output Status Group", "Output5", "R", 0},
                                     {"Input/Output Status Group", "Output6", "R", 0},
                                     {"Input/Output Status Group", "User Input1", "R", 0},
                                     {"Input/Output Status Group", "User Input2", "R", 0},
                                     {"Input/Output Status Group", "User Input3", "R", 0},
                                     {"Input/Output Status Group", "User Input4", "R", 0},
                                     {"Input/Output Status Group", "User Input5", "R", 0},
                                     {"Input/Output Status Group", "User Input6", "R", 0},
                                     {"Input/Output Status Group", "User Input7", "R", 0},
                                     {"Input/Output Status Group", "User Input8", "R", 0},
                                     {"Input/Output Status Group", "User Input9", "R", 0},
                                     {"Input/Output Status Group", "Remote Output1", "R", 0},
                                     {"Input/Output Status Group", "Remote Output2", "R", 0},
                                     {"Input/Output Status Group", "Remote Output3", "R", 0},
                                     {"Input/Output Status Group", "Remote Output4", "R", 0},
                                     {"Input/Output Status Group", "Remote Output5", "R", 0},
                                     {"Input/Output Status Group", "Remote Output6", "R", 0},
                                     {"Input/Output Status Group", "Remote Output7", "R", 0},
                                     {"Input/Output Status Group", "Remote Output8", "R", 0},
                                     {"Input/Output Status Group", "Servo On Output", "R", 0},
                                     {"Input/Output Status Group", "Alarm Output", "R", 0},
                                     {"Input/Output Status Group", "In-position Output", "R", 0},
                                     {"Input/Output Status Group", "Compare1 Output", "R", 0},
                                     {"Input/Output Status Group", "Compare2 Output", "R", 0},
                                     {"Input/Output Status Group", "Warning Output", "R", 0},
                                     {"Input/Output Status Group", "Brake Output", "R", 0},
                                     {"Input/Output Status Group", "Reset", "W", 0},
                                     {"Input/Output Status Group", "EMG", "W", 0},
                                     {"Input/Output Status Group", "Alarm Reset", "W", 0},
                                     {"Input/Output Status Group", "Clear Logic Position", "W", 0},
                                     {"Input/Output Status Group", "Clear Real Position", "W", 0},
                                     {"Input/Output Status Group", "Run CW", "W", 0},
                                     {"Input/Output Status Group", "Run CCW", "W", 0},
                                     {"Input/Output Status Group", "Go Absolute Position", "W", 0},
                                     {"Input/Output Status Group", "Go Incremental Position", "W", 0},
                                     {"Input/Output Status Group", "Start Index Mode", "W", 0},
                                     {"Input/Output Status Group", "Start Program Mode", "W", 0},
                                     {"Input/Output Status Group", "Home Search", "W", 0},
                                     {"Input/Output Status Group", "Stop Direct", "W", 0},
                                     {"Input/Output Status Group", "Slow Down Stop", "W", 0},
                                     {"Input/Output Status Group", "Pause", "W", 0},
                                     {"Input/Output Status Group", "Stop Program Mode", "W", 0},
                                     {"Input/Output Status Group", "PositionOverride", "W", 0},
                                     {"Input/Output Status Group", "Servo On", "W", 0},
                                     {"Input/Output Status Group", "Save Parameter", "W", 0}};

    const char *jsonOut = nullptr;
    int iRet;

    for (auto &p : params)
    {
        // write if "W" or "RW"
        if (strcmp(p.rw, "W") == 0 || strcmp(p.rw, "RW") == 0)
        {
            iRet = acs_WriteParamter(aSdkHandle, p.category.c_str(), p.parameterName.c_str(), p.value, &jsonOut);
            if (iRet == AC_OK)
                printf("Write %s: %s\n", p.parameterName.c_str(), jsonOut);
            else
                printf("Write %s failed: %d\n", p.parameterName.c_str(), iRet);
        }

        // read if "R" or "RW"
        if (strcmp(p.rw, "R") == 0 || strcmp(p.rw, "RW") == 0)
        {
            iRet = acs_ReadParamter(aSdkHandle, p.category.c_str(), p.parameterName.c_str(), &jsonOut);
            if (iRet == AC_OK)
                printf("Read  %s: %s\n", p.parameterName.c_str(), jsonOut);
            else
                printf("Read  %s failed: %d\n", p.parameterName.c_str(), iRet);
        }
    }
}


//-------------------------------------------------------------------------------
//① 설       명  : 
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void testReadParameter(void* aSdkHandle)
{
	testReadInformation(aSdkHandle);
	//testReadOperationControlGroup(aSdkHandle);
	//testReadMonitoringDataGroup(aSdkHandle);
	//testReadInputOutputSettingsGroup(aSdkHandle);
	//testReadORGParametersSettingsGroup(aSdkHandle);
	//testReadOPParmSettingGroup(aSdkHandle);	
	//testReadCommunicationGroup(aSdkHandle);
	//testReadBitSettingsGroup(aSdkHandle);
	//testReadInOutStatusGroup(aSdkHandle);

}

//-------------------------------------------------------------------------------
//① 설       명  : 
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
void testReadWriteParameter(void* aSdkHandle)
{
	TestReadInformation(aSdkHandle);
	TestReadWriteOperationControlGroup(aSdkHandle);
	TestReadMonitoringDataGroup(aSdkHandle);
	TestReadWriteInputOutputSettingsGroup(aSdkHandle);
	TestReadWriteCommunicationGroup(aSdkHandle);
	TestReadWriteBitSettingsGroup(aSdkHandle);
	TestReadWriteORGParametersSettingsGroup(aSdkHandle);
	TestReadWriteOperationParametersSettingsGroup(aSdkHandle);
	TestReadWriteInputOutputStatusGroup(aSdkHandle);
}

//-------------------------------------------------------------------------------
//① 설       명  : 
//② 인       수  :	
//③ 리       턴  :
//-------------------------------------------------------------------------------
int OnSearchResultMsg(const char* aJsonMsg)
{
	printf("on result : %s", aJsonMsg);

	return AC_OK;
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
			iRet = acs_setSaveAllParamters(deviceHandle);
			if (iRet == AC_OK)
			printf("acs_setSaveAllParamters ok ");
			else
			printf("acs_setSaveAllParamters : fail, %d", iRet);

			//servoEnable(deviceHandle, true);

			 testReadParameter(deviceHandle);

			// testReadWriteParameter(deviceHandle);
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
	std::cout << " >> ACSMotion Info : " << pInfo->name << ", " << pInfo->company
			<< ", " << pInfo->builddate << std::endl;

	useAPI(sdkPath.c_str(), osArch);

	ACS_UnloadLibrary(hInst);
}