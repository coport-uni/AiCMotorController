using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Threading.Tasks;

namespace ACSMotion.Sample.Enums
{
    /// <summary>
    /// High-level lifecycle state of a device.
    /// </summary>
    public enum DeviceState
    {
        Idle,        // Waiting/standby state (no active motion)
        Running,     // Actively operating
        Stopped,     // Stopped state (intentionally halted)
        Error        // Error/fault state
    }
}