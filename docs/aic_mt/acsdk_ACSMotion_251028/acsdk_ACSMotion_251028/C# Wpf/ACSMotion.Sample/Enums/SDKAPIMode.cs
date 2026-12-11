using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Threading.Tasks;

namespace ACSMotion.Sample.Enums
{
    public enum SDKAPIMode
    {
        None,
        PosTimerStart,
        Search,
        GetDriverInfo,
        AlarmSatus,
        IOStatus,
        RunningMode,
        GetServo,
        ServoEnable,
        Monitoring,
        MoveCW,
        MoveCCW,
        StopSlow,
        Reset,
        AlarmReset,
        ClearPosition,
        EmgStop,
        AbsPos,
        IncPos,
        GoHome,
        WriteParameter,
        ReadParameter,
        Disconnect,
        ConditionLoop,
    }
}
