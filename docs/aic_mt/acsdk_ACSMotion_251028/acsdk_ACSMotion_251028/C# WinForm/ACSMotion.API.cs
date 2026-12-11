using System;
using System.Runtime.InteropServices;
using System.Text;
using static ACSMotion_API_Loader.ACSMotionSDK2;

namespace ACSMotion_API_Loader
{
    public static class acs_return
    {
        // 정상
        public const int AC_OK = 1;
        public const int AC_CONTINUE = 2;

        // 일반 에러
        public const int AC_ERROR_SERIAL_ERROR = -1;
        public const int AC_ERROR_FREEFAIL = -1000;
        public const int AC_ERROR_NOFILE = -1001;
        public const int AC_ERROR_NULL = -1002;
        public const int AC_ERROR_PARSING = -1003;
        public const int AC_ERROR_TIMEOUT = -1004;
        public const int AC_ERROR_FAIL = -1005;
        public const int AC_ERROR_NOT_SUPPORTED_CATEGORY = -1006;
        public const int AC_ERROR_NOT_SUPPORTED_PARAMETER = -1008;
        public const int AC_ERROR_LENGTH = -1009;
        public const int AC_ERROR_OPENFAIL = -1010;
        public const int AC_ERROR_NOT_DEFINED = -1011;
        public const int AC_ERROR_PARSING_JSON = -1012;
        public const int AC_ERROR_CHANGE_FAIL = -1013;
        public const int AC_ERROR_INDEX = -1014;
        public const int AC_ERROR_UNKNOWN = -1015;
        public const int AC_ERROR_UNSUPPORTED_PRODUCT = -1016;
        public const int AC_ERROR_UNSUPPORTED_INSTANCE = -1017;
        public const int AC_ERROR_DISCONNECTED = -1020;

        // Modbus / 통신 무결성
        public const int AC_ERROR_CRC16 = -1100;
        public const int AC_ERROR_MODBUS_01 = -1101;
        public const int AC_ERROR_MODBUS_02 = -1102;
        public const int AC_ERROR_MODBUS_03 = -1103;
        public const int AC_ERROR_MODBUS_04 = -1104;
        public const int AC_ERROR_MODBUS_05 = -1105;
        public const int AC_ERROR_MODBUS_06 = -1106;
        public const int AC_ERROR_MODBUS_0A = -1107;
        public const int AC_ERROR_MODBUS_0B = -1108;
        public const int AC_ERROR_MODBUS_00 = -1109;
        public const int AC_ERROR_CHECKSUM = -1120;

        // 제품/모델 에러
        public const int AC_ERROR_MODEL = -1200;

        // 원격 호출
        public const int AC_ERROR_TRANSIENT_FAIL = -1300;
        public const int AC_ERROR_BUSY = -1301;
        public const int AC_ERROR_SHUTDOWN = -1302;
        public const int AC_ERROR_WRITE_FAIL = -1303;
        public const int AC_ERROR_CHANNEL_CONNECTING = -1305;

        // 기타
        public const int AC_ERROR_OVERFLOW_LENGTH = -1400;
    }

    [StructLayout(LayoutKind.Sequential)]
    public struct ACGUID
    {
        public uint Data1;
        public ushort Data2;
        public ushort Data3;
        [MarshalAs(UnmanagedType.ByValArray, SizeConst = 8)]
        public byte[] Data4;
    }

    [UnmanagedFunctionPointer(CallingConvention.Cdecl, CharSet = CharSet.Ansi)]
    public delegate int DoOnMsgResult([MarshalAs(UnmanagedType.LPStr)] string aJsonMsg);

    // TCP 상태용 콜백
    [UnmanagedFunctionPointer(CallingConvention.Cdecl, CharSet = CharSet.Ansi)]
    public delegate int DoOnConnectStatus(
                            long aContext,
                            [MarshalAs(UnmanagedType.LPStr)] string aMsg,
                            int aStatus,
                            [MarshalAs(UnmanagedType.LPStr)] string aBuff);

    [StructLayout(LayoutKind.Sequential)]
    public struct ACSDK_Info
    {
        public int major;
        public int minor;
        public int patch;
        public int build;

        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 128)]
        public string name;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 256)]
        public string description;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 128)]
        public string company;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 64)]
        public string category;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 64)]
        public string builddate;

        public ACGUID guid;
    }

    // Enum: CommandType
    public enum CommandType
    {
        CMD_NONE = 0,   // None Command
        CMD_ABS = 1,    // ABS Command
        CMD_INC = 2,    // INC Command
        CMD_IRD = 3,    // Input Read Command (IRD)
        CMD_HOM = 4,    // Home Search Command (HOM)
        CMD_OPC = 5,    // Output Control Command (OPC)
        CMD_CMP = 6,    // Compare Command (CMP)
        CMD_OPT = 7,    // Output Pulse Command (OPT)
        CMD_ICJ = 8,    // Input Conditional Jump Command (ICJ)
        CMD_JMP = 9,    // Jump Command (JMP)
        CMD_REP = 10,   // Repeat Command (REP)
        CMD_RPE = 11,   // Repeat End Command (RPE)
        CMD_END = 12,   // End Command
        CMD_POS = 13,   // Position Command (POS)
        CMD_TIM = 14    // Delay Time Command (TIM)
    }

    // NoneCommand
    [StructLayout(LayoutKind.Sequential)]
    public struct NoneCommand { }

    // MotionCommand
    [StructLayout(LayoutKind.Sequential)]
    public struct MotionCommand
    {
        public int Position;          // Position (-2147483648 ~ 2147483647)
        public int StartSpeedLev;     // Start speed level (1 ~ 6)
        public int StartSpeed;        // Start speed (1 ~ 500000)
        public int MaxSpeedLev;       // Maximum speed level (1 ~ 6)
        public int MaxSpeed;          // Maximum speed (1 ~ 50000)
        public int AccelTimeLev;      // Acceleration time level (1 ~ 6)
        public int AccelTime;         // Acceleration time (1 ~ 10000)
        public int DecelTimeLev;      // Deceleration time level (1 ~ 6)
        public int DecelTime;         // Deceleration time (1 ~ 10000)
        public int SCurveEnable;      // S-Curve enable flag (0: Disable, 1: Enable)
        public int SCurveAccDecTime;  // S-Curve acceleration/deceleration time (1 ~ 10000)
        public int ContinueEnable;    // Continuous operation flag (0: Disable, 1: Enable)
    }

    // HomeCommand
    [StructLayout(LayoutKind.Sequential)]
    public struct HomeCommand
    {
        public int HomeSearchMode; // Home search mode (0 ~ 3)
    }

    // InputConditionalJumpCommand
    [StructLayout(LayoutKind.Sequential)]
    public struct InputConditionalJumpCommand
    {
        public int InputPort; // Input port number (0 ~ 8)
        public int Step;      // Step number (0 ~ 255)
    }

    // InputReadCommand
    [StructLayout(LayoutKind.Sequential)]
    public struct InputReadCommand
    {
        public int InputPort; // Input port number (0 ~ 8)
    }

    // OutputControlCommand
    [StructLayout(LayoutKind.Sequential)]
    public struct OutputControlCommand
    {
        public int OutputPort; // Output port number (0 ~ 9)
        public int OnOff;      // Output enable state (0: Off, 1: On)
    }

    // OutputPulseCommand
    [StructLayout(LayoutKind.Sequential)]
    public struct OutputPulseCommand
    {
        public int OutputPort;    // Output port number (0 ~ 9)
        public int NextStepOnOff; // Next step output enable state (0: Off, 1: On)
        public int OnTimeLev;     // Output hold time level (1 ~ 6)
        public int OnTime;        // Output hold time (1 ~ 10000)
    }

    // JumpCommand
    [StructLayout(LayoutKind.Sequential)]
    public struct JumpCommand
    {
        public int Step; // Step number (0 ~ 255)
    }

    // RepeatCommand
    [StructLayout(LayoutKind.Sequential)]
    public struct RepeatCommand
    {
        public int RepeatCount; // Repeat count (1 ~ 255)
    }

    // RepeatEndCommand
    [StructLayout(LayoutKind.Sequential)]
    public struct RepeatEndCommand { }

    // EndCommand
    [StructLayout(LayoutKind.Sequential)]
    public struct EndCommand { }

    // PositionCommand
    [StructLayout(LayoutKind.Sequential)]
    public struct PositionCommand
    {
        public int Position; // Position (-2147483648 ~ 2147483647)
    }

    // DelayTimeCommand
    [StructLayout(LayoutKind.Sequential)]
    public struct DelayTimeCommand
    {
        public int DelayTimeLev; // Delay time level (1 ~ 6)
        public int DelayTime;    // Delay time (1 ~ 10000)
    }

    // CompareCommand
    [StructLayout(LayoutKind.Sequential)]
    public struct CompareCommand
    {
        public int Position;      // Position (-2147483648 ~ 2147483647)
        public int ComparePort;   // Compare port number (1 ~ 2)
        public int CompareMode;   // Compare mode (0 ~ 3)
        public int PulseWidth;    // Pulse width (0 ~ 1000)
        public int PulsePeriod;   // Pulse period (1 ~ 2147483647)
    }

    // CommandUnion
    [StructLayout(LayoutKind.Explicit)]
    public struct CommandUnion
    {
        [FieldOffset(0)] public NoneCommand none;
        [FieldOffset(0)] public MotionCommand motion;
        [FieldOffset(0)] public HomeCommand home;
        [FieldOffset(0)] public InputConditionalJumpCommand icj;
        [FieldOffset(0)] public InputReadCommand ird;
        [FieldOffset(0)] public OutputControlCommand opc;
        [FieldOffset(0)] public OutputPulseCommand opt;
        [FieldOffset(0)] public JumpCommand jmp;
        [FieldOffset(0)] public RepeatCommand rep;
        [FieldOffset(0)] public RepeatEndCommand rpe;
        [FieldOffset(0)] public EndCommand end;
        [FieldOffset(0)] public PositionCommand pos;
        [FieldOffset(0)] public DelayTimeCommand tim;
        [FieldOffset(0)] public CompareCommand cmp;
    }

    // TProgData
    [StructLayout(LayoutKind.Sequential)]
    public struct TProgData
    {
        public CommandType command;       // Command type
        public CommandUnion info;         // Command data
    }

    public class ACSMotionSDK
    {
        private const string sdkDllPath = "../../../acsdk/ACSMotion_x64.dll";

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern IntPtr acs_info();

        public static ACSDK_Info GetACSDKInfo()
        {
            IntPtr infoPtr = acs_info();
            ACSDK_Info info = Marshal.PtrToStructure<ACSDK_Info>(infoPtr);

            return info;
        }


        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_init(string aLibPath, string aArch, int aProductType);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern void acs_free();

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern IntPtr acs_addDevice();

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_deleteDevice(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern void acs_ClearDevice();

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        public static extern int acs_configProtocol(
                                    IntPtr aAxisHandle,
                                    int aProtocolTimeoutMs,
                                    int aRetryCount);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        public static extern int acs_configTCP(
                                    IntPtr aAxisHandle,
                                    [MarshalAs(UnmanagedType.LPStr)] string aAddress,
                                    int aPort,
                                    int aTimeoutMs,
                                    [MarshalAs(UnmanagedType.U1)] bool aAsyncConnect,
                                    [MarshalAs(UnmanagedType.U1)] bool aAutoReconnection,
                                    int aReconnectionIntervalMs,
                                    int aReconnectionCount);

        [DllImport(sdkDllPath, CharSet = CharSet.Ansi, CallingConvention = CallingConvention.Cdecl)]
        static public extern void acs_searchDevice(DoOnMsgResult aCallback);

        [DllImport(sdkDllPath, CharSet = CharSet.Ansi, CallingConvention = CallingConvention.Cdecl)]
        public static extern int acs_getConnectStatus(
                                    IntPtr aAxisHandle,
                                    DoOnConnectStatus aCallback,
                                    long aContext);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_connect(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_ConnectAll();

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_disconnect(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_DisconnectAll();

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getVersion(
                                    IntPtr aAxisHandle,
                                    out IntPtr outDriver,
                                    out IntPtr outController,
                                    out IntPtr outModelName);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setReset(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setAlarmReset(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getAlarmType(
                                    IntPtr aAxisHandle,
                                    ref int aAlarmType);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setSaveAllParamters(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setServoEnable(IntPtr aAxisHandle, [MarshalAs(UnmanagedType.U1)] bool aEnabled);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getServoEnable(IntPtr aAxisHandle, [MarshalAs(UnmanagedType.U1)] out bool aEnabled);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setProgramStep(IntPtr aAxisHandle, int aStep);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setStartProgramMode(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setStartIndexMode(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setProgramPause(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setSlowDownStop(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setEmergencyStop(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setHomeSearchMethod(IntPtr aAxisHandle, int aMethod);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setStartHomeSearch(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setPositionOverride(
                                    IntPtr aAxisHandle,
                                    int aPosition);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setSpeedOverride(
                                    IntPtr aAxisHandle,
                                    int aSpeed);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setClearLogicPosition(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setClearRealPosition(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setClearPosition(IntPtr aAxisHandle);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getLogicPosition(IntPtr aAxisHandle, ref int aPos);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getRealPosition(IntPtr aAxisHandle, ref int aPos);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getLogicSpeed(IntPtr aAxisHandle, ref int aSpeed);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getRealSpeed(IntPtr aAxisHandle, ref int aSpeed);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getRunningMode(
                                    IntPtr aAxisHandle,
                                    ref int aRunningMode);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getPinInput(
                                    IntPtr aAxisHandle,
                                    ref int aInputStatus);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getPinOutput(
                                    IntPtr aAxisHandle,
                                    ref int aOutputStatus);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getDigitalInput(
                                    IntPtr aAxisHandle,
                                    int aIndex,
                                    ref int aInputStatus);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getDriveAlarmStatus(
                                    IntPtr aAxisHandle,
                                    ref int aAlarmStatus,
                                    ref int aWarning);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setHomeSearchPos(
                                    IntPtr aAxisHandle,
                                    int aPosition,
                                    int aMethod);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setMoveAbsPos(
                                    IntPtr aAxisHandle,
                                    int aStartSpeed,
                                    int aMaxSpeed,
                                    int aAccelTime,
                                    int aDecelTime,
                                    int aPosition);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setMoveIncPos(
                                    IntPtr aAxisHandle,
                                    int aStartSpeed,
                                    int aMaxSpeed,
                                    int aAccelTime,
                                    int aDecelTime,
                                    int aPosition);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setMove(
                                    IntPtr aAxisHandle,
                                    int aCmdMode,
                                    int aStartSpeed,
                                    int aMaxSpeed,
                                    int aAccelTime,
                                    int aDecelTime);

        [DllImport(sdkDllPath, CharSet = CharSet.Ansi, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getInPosition(
                                    IntPtr aAxisHandle,
                                    [MarshalAs(UnmanagedType.U1)] out bool aInPosition);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_ReadParamter(
                                    IntPtr aAxisHandle,
                                    [MarshalAs(UnmanagedType.LPStr)] string aCategory,
                                    [MarshalAs(UnmanagedType.LPStr)] string aParameterName,
                                    out IntPtr outJsonRet);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_WriteParamter(
                                IntPtr aAxisHandle,
                                [MarshalAs(UnmanagedType.LPStr)] string aCategory,
                                [MarshalAs(UnmanagedType.LPStr)] string aParameterName,
                                long aValue,
                                out IntPtr outJsonRet);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getLogicRotationSpeed(IntPtr aAxisHandle, ref int aSpeed);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getRealRotationSpeed(IntPtr aAxisHandle, ref int aSpeed);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getProgramStep(IntPtr aAxisHandle, ref int aStep);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getRemoteOutput(IntPtr aAxisHandle, ref int aOutputStatus);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getTemperature(IntPtr aAxisHandle, ref int aTemperature);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getLoadFactor(IntPtr aAxisHandle, ref int aLoadFactor);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getOperationStateH(IntPtr aAxisHandle, ref int aOperationState);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getOperationStateL(IntPtr aAxisHandle, ref int aOperationState);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getIOAxisStatus(
                                IntPtr aAxisHandle,
                                out IntPtr aStatusBuf);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getMotionStatus(
                                IntPtr aAxisHandle,
                                out IntPtr aStatusBuf);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_getAllStatus(
                                IntPtr aAxisHandle,
                                out IntPtr aStatusBuf);

        [DllImport(sdkDllPath, CallingConvention = CallingConvention.Cdecl)]
        static public extern int acs_setProgramCommand(IntPtr aAxisHandle, int aStep, ref TProgData progData);

    }

    //-------------------------------------------------------------------------
    public class ACSMotionSDK2
    {
        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern IntPtr LoadLibrary(string dllToLoad);

        [DllImport("kernel32.dll", SetLastError = true)]
        private static extern bool FreeLibrary(IntPtr hModule);

        [DllImport("kernel32.dll", CharSet = CharSet.Ansi, SetLastError = true)]
        private static extern IntPtr GetProcAddress(IntPtr hModule, string procedureName);

        //acsMotion delegate---------------------------------------------------------------------
        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate IntPtr acs_info_delegate();

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_init_delegate(string aLibPath, string aArch, int aProductType);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate void acs_free_delegate();

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate IntPtr acs_addDevice_delegate();

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_deleteDevice_delegate(IntPtr aAxisHandle);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate void acs_ClearDevice_delegate();


        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_configProtocol_delegate(
                                IntPtr aAxisHandle,
                                int aProtocolTimeoutMs,
                                int aRetryCount);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl, CharSet = CharSet.Ansi)]
        public delegate int acs_configTCP_delegate(
                                IntPtr aAxisHandle,
                                [MarshalAs(UnmanagedType.LPStr)] string aAddress,
                                int aPort,
                                int aTimeoutMs,
                                [MarshalAs(UnmanagedType.U1)] bool aAsyncConnect,
                                [MarshalAs(UnmanagedType.U1)] bool aAutoReconnection,
                                int aReconnectionIntervalMs,
                                int aReconnectionCount);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate void acs_searchDevice_delegate(DoOnMsgResult aCallback);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl, CharSet = CharSet.Ansi)]
        public delegate int acs_getConnectStatus_delegate(
                                IntPtr aAxisHandle,
                                DoOnConnectStatus aCallback,
                                long aContext);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_connect_delegate(
                                    IntPtr aAxisHandle);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_ConnectAll_delegate();

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_disconnect_delegate(IntPtr aAxisHandle);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_DisconnectAll_delegate();

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_getVersion_delegate(
                                IntPtr aAxisHandle,
                                out IntPtr outDriver,
                                out IntPtr outController,
                                out IntPtr outModelName);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_setReset_delegate(IntPtr aAxisHandle);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_setAlarmReset_delegate(IntPtr aAxisHandle);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_getAlarmType_delegate(
                                   IntPtr aAxisHandle,
                                   ref int aAlarmType);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_setSaveAllParamters_delegate(IntPtr aAxisHandle);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_setServoEnable_delegate(IntPtr aAxisHandle, [MarshalAs(UnmanagedType.U1)] bool aEnabled);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_getServoEnable_delegate(IntPtr aAxisHandle, [MarshalAs(UnmanagedType.U1)] out bool aEnabled);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_setProgramStep_delegate(IntPtr aAxisHandle, int aStep);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_setStartProgramMode_delegate(IntPtr aAxisHandle);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_setStartIndexMode_delegate(IntPtr aAxisHandle);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_setProgramPause_delegate(IntPtr aAxisHandle);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_setSlowDownStop_delegate(IntPtr aAxisHandle);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_setEmergencyStop_delegate(IntPtr aAxisHandle);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_setHomeSearchMethod_delegate(IntPtr aAxisHandle, int aMethod);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_setStartHomeSearch_delegate(IntPtr aAxisHandle);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_setPositionOverride_delegate(
                                   IntPtr aAxisHandle,
                                   int aPosition);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_setSpeedOverride_delegate(
                                   IntPtr aAxisHandle,
                                    int aSpeed);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_setClearLogicPosition_delegate(IntPtr aAxisHandle);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_setClearRealPosition_delegate(IntPtr aAxisHandle);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_setClearPosition_delegate(IntPtr aAxisHandle);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_getLogicPosition_delegate(IntPtr aAxisHandle, ref int aPos);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_getRealPosition_delegate(IntPtr aAxisHandle, ref int aPos);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_getLogicSpeed_delegate(IntPtr aAxisHandle);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_getRealSpeed_delegate(IntPtr aAxisHandle);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_getRunningMode_delegate(
                                   IntPtr aAxisHandle,
                                   ref int aRunningMode);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_getPinInput_delegate(
                                   IntPtr aAxisHandle,
                                   ref int aInputStatus);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_getPinOutput_delegate(
                                   IntPtr aAxisHandle,
                                   ref int aOutputStatus);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_getDigitalInput_delegate(
                                   IntPtr aAxisHandle,
                                   int aIndex,
                                   ref int aInputStatus);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_getDriveAlarmStatus_delegate(
                                   IntPtr aAxisHandle,
                                   ref int aAlarmStatus,
                                   ref int aWarning);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_setHomeSearchPos_delegate(
                                   IntPtr aAxisHandle,
                                   int aPosition,
                                   int aMethod);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_setMoveAbsPos_delegate(
                                   IntPtr aAxisHandle,
                                   int aStartSpeed,
                                   int aMaxSpeed,
                                   int aAccelTime,
                                   int aDecelTime,
                                   int aPosition);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_setMoveIncPos_delegate(
                                   IntPtr aAxisHandle,
                                   int aStartSpeed,
                                   int aMaxSpeed,
                                   int aAccelTime,
                                   int aDecelTime,
                                   int aPosition);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_setMove_delegate(
                                   IntPtr aAxisHandle,
                                   int aCmdMode,
                                   int aStartSpeed,
                                   int aMaxSpeed,
                                   int aAccelTime,
                                   int aDecelTime);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl, CharSet = CharSet.Ansi)]
                                   public delegate int acs_getInPosition_delegate(
                                   IntPtr aAxisHandle,
                                   [MarshalAs(UnmanagedType.U1)] out bool aInPosition);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_ReadParamter_delegate(
                                    IntPtr aAxisHandle,
                                    string aCategory,
                                    string aParameterName,
                                    out IntPtr outJsonRet);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_WriteParamter_delegate(
                                    IntPtr aAxisHandle,
                                    string aCategory,
                                    string aParameterName,
                                    long aValue,
                                    out IntPtr outJsonRet);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_getLogicRotationSpeed_delegate(
                                   IntPtr aAxisHandle,
                                   ref int aSpeed);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_getRealRotationSpeed_delegate(
                                   IntPtr aAxisHandle,
                                   ref int aSpeed);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_getProgramStep_delegate(
                                   IntPtr aAxisHandle,
                                   ref int aStep);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_getRemoteOutput_delegate(
                                   IntPtr aAxisHandle,
                                   ref int aOutputStatus);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_getTemperature_delegate(
                                   IntPtr aAxisHandle,
                                   ref int aTemperature);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_getLoadFactor_delegate(
                                   IntPtr aAxisHandle,
                                   ref int aLoadFactor);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_getOperationStateH_delegate(
                                   IntPtr aAxisHandle,
                                   ref int aOperationState);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_getOperationStateL_delegate(
                                   IntPtr aAxisHandle,
                                   ref int aOperationState);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_getIOAxisStatus_delegate(
                                    IntPtr aAxisHandle,
                                    out IntPtr aStatusBuf);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_getMotionStatus_delegate(
                                    IntPtr aAxisHandle,
                                    out IntPtr aStatusBuf);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_getAllStatus_delegate(
                                    IntPtr aAxisHandle,
                                    out IntPtr aStatusBuf);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        public delegate int acs_setProgramCommand_delegate(
                                   IntPtr aAxisHandle,
                                   int aStep,
                                   ref TProgData progData);

        public acs_info_delegate acs_info;
        public acs_init_delegate acs_init;
        public acs_free_delegate acs_free;
        public acs_addDevice_delegate acs_addDevice;
        public acs_deleteDevice_delegate acs_deleteDevice;
        public acs_ClearDevice_delegate acs_ClearDevice;
        public acs_configProtocol_delegate acs_configProtocol;
        public acs_configTCP_delegate acs_configTCP;
        public acs_searchDevice_delegate acs_searchDevice;
        public acs_getConnectStatus_delegate acs_getConnectStatus;
        public acs_connect_delegate acs_connect;
        public acs_ConnectAll_delegate acs_ConnectAll;
        public acs_disconnect_delegate acs_disconnect;
        public acs_DisconnectAll_delegate acs_DisconnectAll;
        public acs_getVersion_delegate acs_getVersion;
        public acs_setReset_delegate acs_setReset;
        public acs_setAlarmReset_delegate acs_setAlarmReset;
        public acs_getAlarmType_delegate acs_getAlarmType;
        public acs_setSaveAllParamters_delegate acs_setSaveAllParamters;
        public acs_setServoEnable_delegate acs_setServoEnable;
        public acs_getServoEnable_delegate acs_getServoEnable;
        public acs_setProgramStep_delegate acs_setProgramStep;
        public acs_setStartProgramMode_delegate acs_setStartProgramMode;
        public acs_setStartIndexMode_delegate acs_setStartIndexMode;
        public acs_setProgramPause_delegate acs_setProgramPause;
        public acs_setSlowDownStop_delegate acs_setSlowDownStop;
        public acs_setEmergencyStop_delegate acs_setEmergencyStop;
        public acs_setHomeSearchMethod_delegate acs_setHomeSearchMethod;
        public acs_setStartHomeSearch_delegate acs_setStartHomeSearch;
        public acs_setPositionOverride_delegate acs_setPositionOverride;
        public acs_setSpeedOverride_delegate acs_setSpeedOverride;
        public acs_setClearLogicPosition_delegate acs_setClearLogicPosition;
        public acs_setClearRealPosition_delegate acs_setClearRealPosition;
        public acs_setClearPosition_delegate acs_setClearPosition;
        public acs_getLogicPosition_delegate acs_getLogicPosition;
        public acs_getRealPosition_delegate acs_getRealPosition;
        public acs_getLogicSpeed_delegate acs_getLogicSpeed;
        public acs_getRealSpeed_delegate acs_getRealSpeed;
        public acs_getRunningMode_delegate acs_getRunningMode;
        public acs_getPinInput_delegate acs_getPinInput;
        public acs_getPinOutput_delegate acs_getPinOutput;
        public acs_getDigitalInput_delegate acs_getDigitalInput;
        public acs_getDriveAlarmStatus_delegate acs_getDriveAlarmStatus;
        public acs_setHomeSearchPos_delegate acs_setHomeSearchPos;
        public acs_setMoveAbsPos_delegate acs_setMoveAbsPos;
        public acs_setMoveIncPos_delegate acs_setMoveIncPos;
        public acs_setMove_delegate acs_setMove;
        public acs_getInPosition_delegate acs_getInPosition;
        public acs_ReadParamter_delegate acs_ReadParamter;
        public acs_WriteParamter_delegate acs_WriteParamter;

        public acs_getLogicRotationSpeed_delegate acs_getLogicRotationSpeed;
        public acs_getRealRotationSpeed_delegate acs_getRealRotationSpeed;
        public acs_getProgramStep_delegate acs_getProgramStep;
        public acs_getRemoteOutput_delegate acs_getRemoteOutput;
        public acs_getTemperature_delegate acs_getTemperature;
        public acs_getLoadFactor_delegate acs_getLoadFactor;
        public acs_getOperationStateH_delegate acs_getOperationStateH;
        public acs_getOperationStateL_delegate acs_getOperationStateL;
        public acs_getIOAxisStatus_delegate acs_getIOAxisStatus;
        public acs_getMotionStatus_delegate acs_getMotionStatus;
        public acs_getAllStatus_delegate acs_getAllStatus;
        public acs_setProgramCommand_delegate acs_setProgramCommand;

        private IntPtr m_moduleHandle;

        public ACSMotionSDK2(string aLibPath, string arch = "x64")//x64, x86
        {
            m_moduleHandle = IntPtr.Zero;

            IntPtr moduleHandle = LoadLibrary(aLibPath + "\\ACSMotion_" + arch + ".dll");
            if (moduleHandle == IntPtr.Zero)
            {
                throw new Exception("Failed to load DLL");
            }

            acs_info = GetFunctionPointer<acs_info_delegate>(moduleHandle, "acs_info");
            acs_init = GetFunctionPointer<acs_init_delegate>(moduleHandle, "acs_init");
            acs_free = GetFunctionPointer<acs_free_delegate>(moduleHandle, "acs_free");
            acs_addDevice = GetFunctionPointer<acs_addDevice_delegate>(moduleHandle, "acs_addDevice");
            acs_deleteDevice = GetFunctionPointer<acs_deleteDevice_delegate>(moduleHandle, "acs_deleteDevice");
            acs_ClearDevice = GetFunctionPointer<acs_ClearDevice_delegate>(moduleHandle, "acs_ClearDevice");
            acs_configProtocol = GetFunctionPointer<acs_configProtocol_delegate>(moduleHandle, "acs_configProtocol");
            acs_configTCP = GetFunctionPointer<acs_configTCP_delegate>(moduleHandle, "acs_configTCP");
            acs_searchDevice = GetFunctionPointer<acs_searchDevice_delegate>(moduleHandle, "acs_searchDevice");
            acs_getConnectStatus = GetFunctionPointer<acs_getConnectStatus_delegate>(moduleHandle, "acs_getConnectStatus");
            acs_connect = GetFunctionPointer<acs_connect_delegate>(moduleHandle, "acs_connect");
            acs_ConnectAll = GetFunctionPointer<acs_ConnectAll_delegate>(moduleHandle, "acs_ConnectAll");
            acs_disconnect = GetFunctionPointer<acs_disconnect_delegate>(moduleHandle, "acs_disconnect");
            acs_DisconnectAll = GetFunctionPointer<acs_DisconnectAll_delegate>(moduleHandle, "acs_DisconnectAll");
            acs_getVersion = GetFunctionPointer<acs_getVersion_delegate>(moduleHandle, "acs_getVersion");
            acs_setReset = GetFunctionPointer<acs_setReset_delegate>(moduleHandle, "acs_setReset");
            acs_setAlarmReset = GetFunctionPointer<acs_setAlarmReset_delegate>(moduleHandle, "acs_setAlarmReset");
            acs_getAlarmType = GetFunctionPointer<acs_getAlarmType_delegate>(moduleHandle, "acs_getAlarmType");
            acs_setSaveAllParamters = GetFunctionPointer<acs_setSaveAllParamters_delegate>(moduleHandle, "acs_setSaveAllParamters");
            acs_setServoEnable = GetFunctionPointer<acs_setServoEnable_delegate>(moduleHandle, "acs_setServoEnable");
            acs_getServoEnable = GetFunctionPointer<acs_getServoEnable_delegate>(moduleHandle, "acs_getServoEnable");
            acs_setProgramStep = GetFunctionPointer<acs_setProgramStep_delegate>(moduleHandle, "acs_setProgramStep");
            acs_setStartProgramMode = GetFunctionPointer<acs_setStartProgramMode_delegate>(moduleHandle, "acs_setStartProgramMode");
            acs_setStartIndexMode = GetFunctionPointer<acs_setStartIndexMode_delegate>(moduleHandle, "acs_setStartIndexMode");
            acs_setProgramPause = GetFunctionPointer<acs_setProgramPause_delegate>(moduleHandle, "acs_setProgramPause");
            acs_setSlowDownStop = GetFunctionPointer<acs_setSlowDownStop_delegate>(moduleHandle, "acs_setSlowDownStop");
            acs_setEmergencyStop = GetFunctionPointer<acs_setEmergencyStop_delegate>(moduleHandle, "acs_setEmergencyStop");
            acs_setHomeSearchMethod = GetFunctionPointer<acs_setHomeSearchMethod_delegate>(moduleHandle, "acs_setHomeSearchMethod");
            acs_setStartHomeSearch = GetFunctionPointer<acs_setStartHomeSearch_delegate>(moduleHandle, "acs_setStartHomeSearch");
            acs_setPositionOverride = GetFunctionPointer<acs_setPositionOverride_delegate>(moduleHandle, "acs_setPositionOverride");
            acs_setSpeedOverride = GetFunctionPointer<acs_setSpeedOverride_delegate>(moduleHandle, "acs_setSpeedOverride");
            acs_setClearLogicPosition = GetFunctionPointer<acs_setClearLogicPosition_delegate>(moduleHandle, "acs_setClearLogicPosition");
            acs_setClearRealPosition = GetFunctionPointer<acs_setClearRealPosition_delegate>(moduleHandle, "acs_setClearRealPosition");
            acs_setClearPosition = GetFunctionPointer<acs_setClearPosition_delegate>(moduleHandle, "acs_setClearPosition");
            acs_getLogicPosition = GetFunctionPointer<acs_getLogicPosition_delegate>(moduleHandle, "acs_getLogicPosition");
            acs_getRealPosition = GetFunctionPointer<acs_getRealPosition_delegate>(moduleHandle, "acs_getRealPosition");
            acs_getLogicSpeed = GetFunctionPointer<acs_getLogicSpeed_delegate>(moduleHandle, "acs_getLogicSpeed");
            acs_getRealSpeed = GetFunctionPointer<acs_getRealSpeed_delegate>(moduleHandle, "acs_getRealSpeed");
            acs_getRunningMode = GetFunctionPointer<acs_getRunningMode_delegate>(moduleHandle, "acs_getRunningMode");
            acs_getPinInput = GetFunctionPointer<acs_getPinInput_delegate>(moduleHandle, "acs_getPinInput");
            acs_getPinOutput = GetFunctionPointer<acs_getPinOutput_delegate>(moduleHandle, "acs_getPinOutput");
            acs_getDigitalInput = GetFunctionPointer<acs_getDigitalInput_delegate>(moduleHandle, "acs_getDigitalInput");
            acs_getDriveAlarmStatus = GetFunctionPointer<acs_getDriveAlarmStatus_delegate>(moduleHandle, "acs_getDriveAlarmStatus");
            acs_setHomeSearchPos = GetFunctionPointer<acs_setHomeSearchPos_delegate>(moduleHandle, "acs_setHomeSearchPos");
            acs_setMoveAbsPos = GetFunctionPointer<acs_setMoveAbsPos_delegate>(moduleHandle, "acs_setMoveAbsPos");
            acs_setMoveIncPos = GetFunctionPointer<acs_setMoveIncPos_delegate>(moduleHandle, "acs_setMoveIncPos");
            acs_setMove = GetFunctionPointer<acs_setMove_delegate>(moduleHandle, "acs_setMove");
            acs_getInPosition = GetFunctionPointer<acs_getInPosition_delegate>(moduleHandle, "acs_getInPosition");
            acs_ReadParamter = GetFunctionPointer<acs_ReadParamter_delegate>(moduleHandle, "acs_ReadParamter");
            acs_WriteParamter = GetFunctionPointer<acs_WriteParamter_delegate>(moduleHandle, "acs_WriteParamter");
            acs_getLogicRotationSpeed = GetFunctionPointer<acs_getLogicRotationSpeed_delegate>(moduleHandle, "acs_getLogicRotationSpeed");
            acs_getRealRotationSpeed = GetFunctionPointer<acs_getRealRotationSpeed_delegate>(moduleHandle, "acs_getRealRotationSpeed");
            acs_getProgramStep = GetFunctionPointer<acs_getProgramStep_delegate>(moduleHandle, "acs_getProgramStep");
            acs_getRemoteOutput = GetFunctionPointer<acs_getRemoteOutput_delegate>(moduleHandle, "acs_getRemoteOutput");
            acs_getTemperature = GetFunctionPointer<acs_getTemperature_delegate>(moduleHandle, "acs_getTemperature");
            acs_getLoadFactor = GetFunctionPointer<acs_getLoadFactor_delegate>(moduleHandle, "acs_getLoadFactor");
            acs_getOperationStateH = GetFunctionPointer<acs_getOperationStateH_delegate>(moduleHandle, "acs_getOperationStateH");
            acs_getOperationStateL = GetFunctionPointer<acs_getOperationStateL_delegate>(moduleHandle, "acs_getOperationStateL");
            acs_getIOAxisStatus = GetFunctionPointer<acs_getIOAxisStatus_delegate>(moduleHandle, "acs_getIOAxisStatus");
            acs_getMotionStatus = GetFunctionPointer<acs_getMotionStatus_delegate>(moduleHandle, "acs_getMotionStatus");
            acs_getAllStatus = GetFunctionPointer<acs_getAllStatus_delegate>(moduleHandle, "acs_getAllStatus");
            acs_setProgramCommand = GetFunctionPointer<acs_setProgramCommand_delegate>(moduleHandle, "acs_setProgramCommand");

            m_moduleHandle = moduleHandle;
        }

        ~ACSMotionSDK2()
        {
            Dispose();
        }

        public void Dispose()
        {
            if (m_moduleHandle != IntPtr.Zero)
            {
                FreeLibrary(m_moduleHandle);
                m_moduleHandle = IntPtr.Zero;
            }

            GC.SuppressFinalize(this);
        }

        public ACSDK_Info GetInfo()
        {
            IntPtr infoPtr = acs_info();
            ACSDK_Info info = Marshal.PtrToStructure<ACSDK_Info>(infoPtr);

            Console.WriteLine(" ======================");
            Console.WriteLine($" Name        : {info.name}");
            Console.WriteLine($" Description : {info.description}");
            Console.WriteLine($" Company     : {info.company}");
            Console.WriteLine($" builddate   : {info.builddate}");
            Console.WriteLine(" ======================");

            return info;
        }

        private T GetFunctionPointer<T>(IntPtr moduleHandle, string functionName)
        {
            IntPtr functionPtr = GetProcAddress(moduleHandle, functionName);
            if (functionPtr == IntPtr.Zero)
            {
                throw new Exception($"Failed to get function pointer for {functionName}");
            }

            return Marshal.GetDelegateForFunctionPointer<T>(functionPtr);
        }

    }
}