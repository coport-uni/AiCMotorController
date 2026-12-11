#pragma once

enum CommandType {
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
};

// None Command
struct NoneCommand {};

// ABS and INC Commands
struct MotionCommand {
    int32_t Position;           // Position (-2147483648 ~ 2147483647)
    int StartSpeedLev;          // Start speed level (1 ~ 6), Setting values ​​of parameters 1 to 5, User Define Value 6
    int StartSpeed;             // Start speed (1 ~ 500000)
    int MaxSpeedLev;            // Maximum speed level (1 ~ 6), Setting values ​​of parameters 1 to 5, User Define Value 6
    int MaxSpeed;               // Maximum speed (1 ~ 50000)
    int AccelTimeLev;           // Acceleration time level (1 ~ 6), Setting values ​​of parameters 1 to 5, User Define Value 6
    int AccelTime;              // Acceleration time (1 ~ 10000)
    int DecelTimeLev;           // Deceleration time level (1 ~ 6), Setting values ​​of parameters 1 to 5, User Define Value 6
    int DecelTime;              // Deceleration time (1 ~ 10000)
    int SCurveEnable;           // S-Curve enable flag (0: Disable, 1: Enable)
    int SCurveAccDecTime;       // S-Curve acceleration/deceleration time (1 ~ 10000)
    int ContinueEnable;         // Continuous operation flag (0: Disable, 1: Enable)
};

// HOM Command
struct HomeCommand {
    int HomeSearchMode; // Home search mode (0 ~ 3)
};

// ICJ Command
struct InputConditionalJumpCommand {
    int InputPort; // Input port number (0 ~ 8)
    int Step;      // Step number (0 ~ 255)
};

// IRD Command
struct InputReadCommand {
    int InputPort; // Input port number (0 ~ 8)
};

// OPC Command
struct OutputControlCommand {
    int OutputPort; // Output port number (0 ~ 9)
    int OnOff;      // Output enable state (0: Off, 1: On)
};

// OPT Command
struct OutputPulseCommand {
    int OutputPort;    // Output port number (0 ~ 9)
    int NextStepOnOff; // Next step output enable state (0: Off, 1: On)
    int OnTimeLev;     // Output hold time level (1 ~ 6), Setting values ​​of parameters 1 to 5, User Define Value 6
    int OnTime;        // Output hold time (1 ~ 10000)
};

// JMP Command
struct JumpCommand {
    int Step; // Step number (0 ~ 255)
};

// REP Command
struct RepeatCommand {
    int RepeatCount; // Repeat count (1 ~ 255)
};

// RPE Command
struct RepeatEndCommand {};

// END Command
struct EndCommand {};

// POS Command
struct PositionCommand {
    int32_t Position; // Position (-2147483648 ~ 2147483647)
};

// TIM Command
struct DelayTimeCommand {
    int DelayTimeLev; // Delay time level (1 ~ 6), Setting values ​​of parameters 1 to 5, User Define Value 6
    int DelayTime;    // Delay time (1 ~ 10000)
};

// CMP Command
struct CompareCommand {
    int32_t     Position;           // Position (-2147483648 ~ 2147483647)
    int         ComparePort;      // Compare port number (1 ~ 2)
    int         CompareMode;      // Compare mode (0 ~ 3)
    int         PulseWidth;       // Pulse width (0 ~ 1000)
    int         PulsePeriod;      // Pulse period (1 ~ 2147483647)
};

// Union of all commands
union CommandUnion {
    NoneCommand                 none;
    MotionCommand               motion;
    HomeCommand                 home;
    InputConditionalJumpCommand icj;
    InputReadCommand            ird;
    OutputControlCommand        opc;
    OutputPulseCommand          opt;
    JumpCommand                 jmp;
    RepeatCommand               rep;
    RepeatEndCommand            rpe;
    EndCommand                  end;
    PositionCommand             pos;
    DelayTimeCommand            tim;
    CompareCommand              cmp;
};

// Full command data structure
struct TProgData {
    CommandType                 command;    // Command type
    CommandUnion                info;    // Command data
};