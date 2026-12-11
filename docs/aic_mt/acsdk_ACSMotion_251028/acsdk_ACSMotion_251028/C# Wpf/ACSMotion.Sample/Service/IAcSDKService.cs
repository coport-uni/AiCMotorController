using ACSMotion.Sample.Common;
using ACSMotion.Sample.Model;
using System.Collections.Generic;

namespace ACSMotion.Sample.Service
{
    /// <summary>
    /// Contract for high-level operations over the ACSMotion SDK:
    /// device discovery, connections, motion commands, and status queries.
    /// </summary>
    public interface IAcSDKService
    {
        /// <summary>
        /// Create/register a motion controller at the given index and set its address/port.
        /// </summary>
        int AddDevice(string ipAddress, int port, int index);

        /// <summary>
        /// Request device/driver information (result delivered asynchronously via callbacks/messages).
        /// </summary>
        void GetDriverInfo(int index);

        /// <summary>
        /// Start broadcast search for devices on the network.
        /// </summary>
        void Search();

        /// <summary>
        /// Load and initialize the native SDK. Returns SDK metadata on success.
        /// </summary>
        SDKInfo LoadSDK();

        /// <summary>
        /// Unload the SDK and release resources.
        /// </summary>
        void UnLoadSDK();

        /// <summary>
        /// Connect to the device at the specified index.
        /// </summary>
        int Connect(int index);

        /// <summary>
        /// Disconnect from the device at the specified index.
        /// </summary>
        int Disconnect(int index);

        /// <summary>
        /// Disconnect all devices via the SDK global call.
        /// </summary>
        int DisconnectAll();

        /// <summary>
        /// Issue a soft/slow stop to the controller.
        /// </summary>
        void StopMovement(int index);

        // ----- CW (Clockwise) commands -----

        /// <summary>
        /// Execute a CW move using the provided motion profile.
        /// </summary>
        void SetCW(int index, MotionProfile motionProfile);

        /// <summary>
        /// Start a CW jog operation with the provided profile.
        /// </summary>
        void StartCWJog(int index, MotionProfile motionProfile);

        /// <summary>
        /// Stop an ongoing CW jog operation.
        /// </summary>
        void StopCWJog(int index);

        // ----- CCW (Counter-clockwise) commands -----

        /// <summary>
        /// Execute a CCW move using the provided motion profile.
        /// </summary>
        void SetCCW(int index, MotionProfile motionProfile);

        /// <summary>
        /// Start a CCW jog operation with the provided profile.
        /// </summary>
        void StartCCWJog(int index, MotionProfile motionProfile);

        /// <summary>
        /// Stop an ongoing CCW jog operation.
        /// </summary>
        void StopCCWJog(int index);

        /// <summary>
        /// Execute an absolute positioning move with the provided profile.
        /// </summary>
        void SetAbsMove(int index, MotionProfile motionProfile);

        /// <summary>
        /// Execute an incremental move with the provided profile.
        /// </summary>
        void SetIncsMove(int index, MotionProfile motionProfile);

        // ----- Clear & reset -----

        /// <summary>
        /// Reset the device (controller reboot or logical reset depending on implementation).
        /// </summary>
        /// <param name="intdex">Device index (typo preserved for compatibility).</param>
        void Reset(int intdex);

        /// <summary>
        /// Reset/clear alarm state on the device.
        /// </summary>
        /// <remarks>Method name contains a typo; consider <c>AlarmReset</c> in a future version.</remarks>
        void AlramReset(int index);

        /// <summary>
        /// Clear the current position (zero or origin set depending on controller).
        /// </summary>
        void ClearPosition(int index);

        // ----- Get parameters / status -----

        /// <summary>
        /// Query the current alarm status.
        /// </summary>
        void GetAlarmStatus(int index);

        /// <summary>
        /// Query digital I/O status.
        /// </summary>
        void GetIOStatus(int index);

        /// <summary>
        /// Query the current running mode.
        /// </summary>
        void GetRunningMode(int index);

        /// <summary>
        /// Execute a homing routine using the provided profile.
        /// </summary>
        void GoHomePosition(int index, MotionProfile motionProfile);

        // ----- Safety / selection / servo -----

        /// <summary>
        /// Trigger an emergency stop.
        /// </summary>
        void EmergencyStop(int index);

        /// <summary>
        /// Set the active device index and (re)start/stop monitoring depending on the connection flag.
        /// </summary>
        void SetIndex(int index, bool connect);

        /// <summary>
        /// Enable or disable the servo.
        /// </summary>
        void SetServoEnable(int index, bool enable);

        // ----- Loop motion -----

        /// <summary>
        /// Start a looped motion sequence defined by a list of motion profiles.
        /// </summary>
        void StartLoopMotion(int index, List<MotionProfile> motionProfiles);

        /// <summary>
        /// Stop the currently running looped motion sequence.
        /// </summary>
        void StopLoopMotion(int index);
    }
}
