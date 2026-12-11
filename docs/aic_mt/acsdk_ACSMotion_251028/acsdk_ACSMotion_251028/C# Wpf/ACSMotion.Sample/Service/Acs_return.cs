using System.Runtime.InteropServices;

namespace ACSMotion.Sample.Service
{
    /// <summary>
    /// Return codes used by the ACS SDK.
    /// </summary>
    public static class acs_return
    {
        // OK / Continue
        public const int AC_OK = 1;
        public const int AC_CONTINUE = 2;

        // General errors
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

        // Modbus / communication integrity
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

        // Product/model errors
        public const int AC_ERROR_MODEL = -1200;

        // Remote invocation / runtime state
        public const int AC_ERROR_TRANSIENT_FAIL = -1300;
        public const int AC_ERROR_BUSY = -1301;
        public const int AC_ERROR_SHUTDOWN = -1302;
        public const int AC_ERROR_WRITE_FAIL = -1303;
        public const int AC_ERROR_CHANNEL_CONNECTING = -1305;

        // Miscellaneous
        public const int AC_ERROR_OVERFLOW_LENGTH = -1400;
    }

    /// <summary>
    /// GUID structure compatible with unmanaged code.
    /// </summary>
    [StructLayout(LayoutKind.Sequential)]
    public struct ACGUID
    {
        public uint Data1;
        public ushort Data2;
        public ushort Data3;

        [MarshalAs(UnmanagedType.ByValArray, SizeConst = 8)]
        public byte[] Data4;
    }

    /// <summary>
    /// Callback signature for receiving JSON messages from the SDK.
    /// </summary>
    [UnmanagedFunctionPointer(CallingConvention.Cdecl, CharSet = CharSet.Ansi)]
    public delegate int DoOnMsgResult([MarshalAs(UnmanagedType.LPStr)] string aJsonMsg);

    /// <summary>
    /// Callback for TCP connection status notifications.
    /// </summary>
    [UnmanagedFunctionPointer(CallingConvention.Cdecl, CharSet = CharSet.Ansi)]
    public delegate int DoOnConnectStatus(
        long aContext,
        [MarshalAs(UnmanagedType.LPStr)] string aMsg,
        int aStatus,
        [MarshalAs(UnmanagedType.LPStr)] string aBuff);

    /// <summary>
    /// SDK metadata returned from native library.
    /// </summary>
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

    /// <summary>
    /// Program command types supported by the controller.
    /// </summary>
    public enum CommandType
    {
        CMD_NONE = 0,   // None
        CMD_ABS = 1,    // Absolute move
        CMD_INC = 2,    // Incremental move
        CMD_IRD = 3,    // Input Read (IRD)
        CMD_HOM = 4,    // Home search (HOM)
        CMD_OPC = 5,    // Output Control (OPC)
        CMD_CMP = 6,    // Compare (CMP)
        CMD_OPT = 7,    // Output Pulse (OPT)
        CMD_ICJ = 8,    // Input Conditional Jump (ICJ)
        CMD_JMP = 9,    // Jump (JMP)
        CMD_REP = 10,   // Repeat (REP)
        CMD_RPE = 11,   // Repeat End (RPE)
        CMD_END = 12,   // End
        CMD_POS = 13,   // Position (POS)
        CMD_TIM = 14    // Delay Time (TIM)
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
        public int SCurveEnable;      // S-curve enable (0: Disable, 1: Enable)
        public int SCurveAccDecTime;  // S-curve accel/decel time (1 ~ 10000)
        public int ContinueEnable;    // Continuous operation (0: Disable, 1: Enable)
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
        public int OnOff;      // Output state (0: Off, 1: On)
    }

    // OutputPulseCommand
    [StructLayout(LayoutKind.Sequential)]
    public struct OutputPulseCommand
    {
        public int OutputPort;    // Output port number (0 ~ 9)
        public int NextStepOnOff; // Next-step output state (0: Off, 1: On)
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
        public int RepeatCount; // Number of repeats (1 ~ 255)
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

    /// <summary>
    /// Overlay (union) of all command payloads.
    /// </summary>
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

    /// <summary>
    /// Single program step containing command type and its data.
    /// </summary>
    [StructLayout(LayoutKind.Sequential)]
    public struct TProgData
    {
        public CommandType command; // Command type
        public CommandUnion info;   // Command data
    }
}
