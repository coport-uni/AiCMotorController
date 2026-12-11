using ACSMotion.Sample.Common;
using ACSMotion.Sample.Enums;
using ACSMotion.Sample.Model;
using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Threading;
using System.Threading.Tasks;

namespace ACSMotion.Sample.Service
{
    /// <summary>
    /// Per-device motion controller wrapper around the native ACSMotion SDK.
    /// Handles connection, background monitoring, command queues, and loop motion.
    /// </summary>
    public class MotionController : IDisposable
    {
        private readonly object _lockObject = new object();

        private const uint INTERVAl = 10;          // (Unused) Intended base interval (ms).
        private const int COMMAND_CW = 6;          // Native SDK constant for CW move.
        private const int COMMAND_CCW = 7;         // Native SDK constant for CCW move.
        private readonly IntPtr _deviceHandle;     // Native device handle.
        private const int STATUS_SIZE = 20;        // Number of longs returned by acs_getAllStatus (for reference).

        private CancellationTokenSource _cancellationTokenSource;
        private CancellationTokenSource _taskcancellationTokenSource;
        public volatile bool IsDisconnecting;

        private SignalHandler InposHandler = new SignalHandler();

        private readonly ManualResetEventSlim _LoopSignalEvent = new ManualResetEventSlim(false);
        private ManualResetEventSlim _pauseTokenSource = new ManualResetEventSlim(true); // true = not paused

        private Task _monitoringTask;
        private Task _controlTask;
        private Task _LoopTask;

        // Monitoring-command queue (status polling etc.)
        private ConcurrentQueue<SDKAPIMode> _mcommandQueue = new ConcurrentQueue<SDKAPIMode>();
        // Set-command queue (mutating actions; processed with monitoring paused)
        private ConcurrentQueue<SDKAPIMode> _scommandQueue = new ConcurrentQueue<SDKAPIMode>();

        private MotionProfile _motionProfile = new MotionProfile();

        private ACSMotionSDK2 _aCSMotion;

        /// <summary>Raised for UI/VM when a status or operation result is available.</summary>
        public Action<SDKMessage> OnStatusUpdate { get; set; }

        /// <summary>Controller state from this wrapper's perspective.</summary>
        public DeviceState CurrentState { get; set; } = DeviceState.Idle;

        /// <summary>Target device IP.</summary>
        public string IPAddress { get; set; }

        /// <summary>Target device port.</summary>
        public int Port { get; set; }

        /// <summary>Requested servo state for next set operation.</summary>
        public bool ServoEnable;

        private bool _inpos = false;
        /// <summary>In-position flag (derived from status bits).</summary>
        public bool Inpos
        {
            get
            {
                lock (_lockObject)
                {
                    return _inpos;
                }
            }
            set
            {
                lock (_lockObject)
                {
                    _inpos = value;
                }
            }
        }

        /// <summary>True when native connection is established.</summary>
        public bool IsConnected { get; set; } = false;

        /// <summary>Device index in the application.</summary>
        public int _index;
        public int Index
        {
            get { return _index; }
            set { _index = value; }
        }

        public MotionController(IntPtr handle, int index, ACSMotionSDK2 aCSMotion)
        {
            this._aCSMotion = aCSMotion;
            this._index = index;
            this._deviceHandle = handle;
            this._cancellationTokenSource = new CancellationTokenSource();
        }

        /// <summary>
        /// Configure TCP and connect via native SDK.
        /// </summary>
        public int Connect()
        {
            int ret = acs_return.AC_ERROR_FAIL;

            IsDisconnecting = false;
            _pauseTokenSource.Set();

            ret = _aCSMotion.acs_configTCP(
                _deviceHandle,
                IPAddress,
                Port,
                2000,
                false,
                true,
                1000,
                3
            );
            if (ret == acs_return.AC_OK)
            {
                ret = _aCSMotion.acs_connect(_deviceHandle);
                if (ret == acs_return.AC_OK)
                    IsConnected = true;
            }

            return ret;
        }

        /// <summary>
        /// Disconnect native session.
        /// </summary>
        public int Disconnect()
        {
            int ret = acs_return.AC_ERROR_FAIL;
            ret = _aCSMotion.acs_disconnect(_deviceHandle);
            return ret;
        }

        /// <summary>
        /// Start background tasks (monitoring + control queues).
        /// </summary>
        public async void Start()
        {
            if (CurrentState == DeviceState.Running)
            {
                Console.WriteLine("Device is already running or not ready.");
                return;
            }
            if (CurrentState == DeviceState.Stopped)
            {
                _cancellationTokenSource.Dispose();
                _cancellationTokenSource = new CancellationTokenSource();
            }

            if (!IsConnected)
            {
                Console.WriteLine("Device not Connected.");
                return;
            }

            // Ensure monitoring resumes
            IsDisconnecting = false;
            _pauseTokenSource.Set();

            CurrentState = DeviceState.Running;

            var token = _cancellationTokenSource.Token;

            _monitoringTask = Task.Run(() => RunMonitoring(token), token);
            _controlTask = Task.Run(() => RunControl(token), token);

            // Give tasks a moment to spin up (non-blocking handoff)
            await Task.WhenAny(_controlTask, Task.Delay(10));
            await Task.WhenAny(_monitoringTask, Task.Delay(20));
        }

        /// <summary>
        /// Stop background tasks and flush queues (best-effort with timeout).
        /// </summary>
        public async Task Stop()
        {
            if (CurrentState != DeviceState.Running)
                return;

            _mcommandQueue = new ConcurrentQueue<SDKAPIMode>();
            _scommandQueue = new ConcurrentQueue<SDKAPIMode>();

            CurrentState = DeviceState.Stopped;

            _cancellationTokenSource?.Cancel();
            _taskcancellationTokenSource?.Cancel();

            var all = Task.WhenAll(
                _controlTask ?? Task.CompletedTask,
                _monitoringTask ?? Task.CompletedTask,
                _LoopTask ?? Task.CompletedTask
            );

            var finished = await Task.WhenAny(all, Task.Delay(2000));
            if (finished != all)
                Debug.WriteLine(string.Format("{0} Stop timeout; detach tasks", _index));
        }

        /// <summary>
        /// Monitoring task loop: schedules Monitoring command, processes its queue.
        /// </summary>
        private async Task RunMonitoring(CancellationToken token)
        {
            try
            {
                while (!token.IsCancellationRequested)
                {
                    _pauseTokenSource.Wait(token);

                    if (IsDisconnecting)
                        break;

                    AddCommand(SDKAPIMode.Monitoring);
                    ProcessmCommandQueue();

                    await Task.Delay(50, token);
                }
            }
            catch (TaskCanceledException)
            {
                // ignore
            }
        }

        /// <summary>Pause monitoring loop.</summary>
        public void PauseMonitoring()
        {
            Console.WriteLine("PauseMonitoring called.");
            lock (_lockObject)
            {
                _pauseTokenSource.Reset();
            }
        }

        /// <summary>Resume monitoring loop.</summary>
        public void ResumeMonitoring()
        {
            Console.WriteLine("ResumeMonitoring called.");
            lock (_lockObject)
            {
                _pauseTokenSource.Set(); // Resume monitoring
            }
        }

        /// <summary>
        /// Dequeue and process one monitoring command (if any).
        /// </summary>
        private void ProcessmCommandQueue()
        {
            if (_mcommandQueue.Count != 0)
            {
                if (_mcommandQueue.TryDequeue(out var command))
                {
                    sdkAPI(command);
                }
            }
        }

        /// <summary>
        /// Dequeue and process one set command (if any). Pauses monitoring during execution.
        /// </summary>
        private void ProcessSetCommandQueue()
        {
            if (IsDisconnecting)
                return;

            if (_scommandQueue.Count != 0)
            {
                SDKAPIMode command;
                if (_scommandQueue.TryDequeue(out command))
                {
                    PauseMonitoring();
                    try
                    {
                        if (!IsDisconnecting)
                            sdkAPI(command);
                    }
                    finally
                    {
                        ResumeMonitoring();
                    }
                }
            }
        }

        /// <summary>
        /// Device reset (native).
        /// </summary>
        private void ProcessReset()
        {
            lock (_lockObject)
            {
                _aCSMotion.acs_setReset(_deviceHandle);
            }
        }

        /// <summary>
        /// Saturate 64-bit value into 32-bit int range before native call.
        /// </summary>
        private static int ToInt32Saturated(long v)
        {
            if (v > int.MaxValue) return int.MaxValue;
            if (v < int.MinValue) return int.MinValue;
            return (int)v;
        }

        /// <summary>
        /// Dispatch a single API command to the appropriate handler.
        /// </summary>
        private void sdkAPI(SDKAPIMode command)
        {
            switch (command)
            {
                case SDKAPIMode.AlarmSatus:
                    ProcessGetAlarmStatus();
                    break;

                case SDKAPIMode.IOStatus:
                    ProcessGetIOStatus();
                    break;

                case SDKAPIMode.RunningMode:
                    ProcessGetRunningModeStatus();
                    break;

                case SDKAPIMode.ServoEnable:
                    ProcessServoEnable();
                    break;

                case SDKAPIMode.AbsPos:
                    ProcessAbsolutePosition();
                    break;

                case SDKAPIMode.IncPos:
                    ProcessIncrementalPosition();
                    break;

                case SDKAPIMode.ClearPosition:
                    ProcessClearPosition();
                    break;

                case SDKAPIMode.Monitoring:
                case SDKAPIMode.GetDriverInfo:
                    ProcessMonitoring();
                    break;

                case SDKAPIMode.MoveCW:
                    ProcessSetCW();
                    break;

                case SDKAPIMode.StopSlow:
                    ProcessStopSlow();
                    break;

                case SDKAPIMode.AlarmReset:
                    ProcessAlramReset();
                    break;

                case SDKAPIMode.Reset:
                    ProcessReset();
                    break;

                case SDKAPIMode.GoHome:
                    ProcessGoHome();
                    break;

                case SDKAPIMode.EmgStop:
                    ProcessEmgStop();
                    break;

                case SDKAPIMode.MoveCCW:
                    ProcessSetCCW();
                    break;

                default:
                    break;
            }
        }

        /// <summary>Alarm reset.</summary>
        private void ProcessAlramReset()
        {
            lock (_lockObject)
            {
                _aCSMotion.acs_setAlarmReset(_deviceHandle);
            }
        }

        /// <summary>Emergency stop.</summary>
        private void ProcessEmgStop()
        {
            lock (_lockObject)
            {
                _aCSMotion.acs_setEmergencyStop(_deviceHandle);
            }
        }

        /// <summary>
        /// Read all status via native call and publish as <see cref="SDKMessage"/>.
        /// </summary>
        private void ProcessMonitoring()
        {
            if (_aCSMotion == null || IsDisconnecting)
                return;

            SDKMessage message = new SDKMessage(SDKAPIMode.Monitoring);
            message.Index = _index;
            MotionMonitorInfo config = new MotionMonitorInfo();

            IntPtr statusPtr;
            int ret;

            Monitor.Enter(_lockObject);
            try
            {
                if (IsDisconnecting) return;
                ret = _aCSMotion.acs_getAllStatus(_deviceHandle, out statusPtr);
            }
            finally
            {
                Monitor.Exit(_lockObject);
            }

            if (ret != acs_return.AC_OK)
                return;

            // Offsets are 8-byte (long) values
            config.RunningMode = (RunningMode)Marshal.ReadInt64(statusPtr, 0 * sizeof(long));
            config.PosLogic = (int)Marshal.ReadInt64(statusPtr, 1 * sizeof(long));
            config.PosReal = (int)Marshal.ReadInt64(statusPtr, 2 * sizeof(long));
            config.LogicSpeed = (int)Marshal.ReadInt64(statusPtr, 3 * sizeof(long));
            config.RealSpeed = (int)Marshal.ReadInt64(statusPtr, 4 * sizeof(long));
            config.LogicRotation = (int)Marshal.ReadInt64(statusPtr, 5 * sizeof(long));
            config.RealRotation = (int)Marshal.ReadInt64(statusPtr, 6 * sizeof(long));
            config.ProgramStep = (int)Marshal.ReadInt64(statusPtr, 7 * sizeof(long));

            config.AlramStatus.Alram = Marshal.ReadInt64(statusPtr, 8 * sizeof(long));
            config.AlramStatus.Warring = Marshal.ReadInt64(statusPtr, 9 * sizeof(long));

            config.DigitalPinStatus.Pin = Marshal.ReadInt64(statusPtr, 10 * sizeof(long));
            config.DigitalPinStatus.POut = Marshal.ReadInt64(statusPtr, 11 * sizeof(long));
            config.DigitalPinStatus.DigitalInput = Marshal.ReadInt64(statusPtr, 12 * sizeof(long));
            config.DigitalPinStatus.DigitalInput2 = Marshal.ReadInt64(statusPtr, 13 * sizeof(long));
            config.DigitalPinStatus.DigitalInput3 = Marshal.ReadInt64(statusPtr, 14 * sizeof(long));
            config.DigitalPinStatus.RemoteOutPut = Marshal.ReadInt64(statusPtr, 15 * sizeof(long));

            config.Temperature = (int)Marshal.ReadInt64(statusPtr, 16 * sizeof(long));
            config.LoadFactor = (int)Marshal.ReadInt64(statusPtr, 17 * sizeof(long));

            long opStateH = Marshal.ReadInt64(statusPtr, 18 * sizeof(long));
            config.HighState = (int)opStateH;
            config.InPosition = (opStateH & (1 << 1)) != 0;
            config.ServoEnable = (opStateH & (1 << 9)) != 0;

            config.LowState = (int)Marshal.ReadInt64(statusPtr, 19 * sizeof(long));

            _inpos = config.InPosition;
            InposHandler.Signal = _inpos;

            message.DeviceConfiguration = config;

            try
            {
                OnStatusUpdate?.Invoke(message);
            }
            catch (Exception ex)
            {
                Debug.WriteLine(string.Format("Exception during event handler invocation: {0}", ex.Message));
            }
        }

        /// <summary>Issue CW move based on current <see cref="MotionProfile"/>.</summary>
        private void ProcessSetCW()
        {
            if (_motionProfile != null)
            {
                lock (_lockObject)
                {
                    var s = ToInt32Saturated(_motionProfile.StartSpeed);
                    var m = ToInt32Saturated(_motionProfile.MaxSpeed);
                    var a = ToInt32Saturated(_motionProfile.AccelTime);
                    var d = ToInt32Saturated(_motionProfile.DecelTime);

                    _aCSMotion.acs_setMove(_deviceHandle, COMMAND_CW, s, m, a, d);
                }
            }
        }

        /// <summary>Issue CCW move based on current <see cref="MotionProfile"/>.</summary>
        private void ProcessSetCCW()
        {
            if (_motionProfile != null)
            {
                lock (_lockObject)
                {
                    var s = ToInt32Saturated(_motionProfile.StartSpeed);
                    var m = ToInt32Saturated(_motionProfile.MaxSpeed);
                    var a = ToInt32Saturated(_motionProfile.AccelTime);
                    var d = ToInt32Saturated(_motionProfile.DecelTime);

                    _aCSMotion.acs_setMove(_deviceHandle, COMMAND_CCW, s, m, a, d);
                }
            }
        }

        /// <summary>Issue absolute positioning move.</summary>
        private void ProcessAbsolutePosition()
        {
            if (_motionProfile != null)
            {
                lock (_lockObject)
                {
                    _aCSMotion.acs_setMoveAbsPos(
                        _deviceHandle,
                        ToInt32Saturated(_motionProfile.StartSpeed),
                        ToInt32Saturated(_motionProfile.MaxSpeed),
                        ToInt32Saturated(_motionProfile.AccelTime),
                        ToInt32Saturated(_motionProfile.DecelTime),
                        ToInt32Saturated(_motionProfile.Position)
                    );
                }
            }
        }

        /// <summary>Set servo enable/disable on device and notify result.</summary>
        private void ProcessServoEnable()
        {
            lock (_lockObject)
            {
                var ret = _aCSMotion.acs_setServoEnable(_deviceHandle, ServoEnable);
                Thread.Sleep(1000);
                SDKMessage message = new SDKMessage(SDKAPIMode.ServoEnable);
                message.Ret = ret;
                OnStatusUpdate(message);
            }
        }

        // Convenience local setter + enqueue (currently unused externally)
        void SetCW(MotionProfile profile)
        {
            _motionProfile = profile;
            AddSetCommand(SDKAPIMode.MoveCW);
        }

        /// <summary>Issue slow-down stop.</summary>
        void ProcessStopSlow()
        {
            _aCSMotion.acs_setSlowDownStop(_deviceHandle);
        }

        /// <summary>Query servo state (currently logs only).</summary>
        void ProcessGetServo()
        {
            lock (_lockObject)
            {
                bool servo;
                int rc = _aCSMotion.acs_getServoEnable(_deviceHandle, out servo);
                if (rc != acs_return.AC_OK)
                {
                    Debug.WriteLine($"acs_getServoEnable failed: {rc}");
                }
                // If needed, forward via OnStatusUpdate
            }
        }

        /// <summary>Issue absolute move using current profile (helper).</summary>
        private void ProcessGetSetMove()
        {
            lock (_lockObject)
            {
                _aCSMotion.acs_setMoveAbsPos(
                    _deviceHandle,
                    ToInt32Saturated(_motionProfile.StartSpeed),
                    ToInt32Saturated(_motionProfile.MaxSpeed),
                    ToInt32Saturated(_motionProfile.AccelTime),
                    ToInt32Saturated(_motionProfile.DecelTime),
                    ToInt32Saturated(_motionProfile.Position)
                );
            }
        }

        /// <summary>Issue incremental move.</summary>
        private void ProcessIncrementalPosition()
        {
            lock (_lockObject)
            {
                _aCSMotion.acs_setMoveIncPos(
                    _deviceHandle,
                    ToInt32Saturated(_motionProfile.StartSpeed),
                    ToInt32Saturated(_motionProfile.MaxSpeed),
                    ToInt32Saturated(_motionProfile.AccelTime),
                    ToInt32Saturated(_motionProfile.DecelTime),
                    ToInt32Saturated(_motionProfile.Position)
                );
            }
        }

        /// <summary>Execute homing routine based on current profile.</summary>
        private void ProcessGoHome()
        {
            lock (_lockObject)
            {
                _aCSMotion.acs_setHomeSearchMethod(_deviceHandle, (int)_motionProfile.GoHomeMode);
                _aCSMotion.acs_setStartHomeSearch(_deviceHandle);
            }
        }

        /// <summary>Query alarm status and forward to UI.</summary>
        private void ProcessGetAlarmStatus()
        {
            lock (_lockObject)
            {
                MotionMonitorInfo motionMonitorInfo = new MotionMonitorInfo();
                SDKMessage message = new SDKMessage(SDKAPIMode.AlarmSatus);

                int alarm = 0;
                int warning = 0;
                int ret = _aCSMotion.acs_getDriveAlarmStatus(_deviceHandle, ref alarm, ref warning);

                motionMonitorInfo.AlramStatus.Alram = alarm;
                motionMonitorInfo.AlramStatus.Warring = warning;

                message.DeviceConfiguration = motionMonitorInfo;
                message.Ret = ret;

                OnStatusUpdate?.Invoke(message);
            }
        }

        /// <summary>Query I/O status (pin, output, digital inputs) and forward to UI.</summary>
        private void ProcessGetIOStatus()
        {
            lock (_lockObject)
            {
                int ret;

                int pin = 0;
                int pout = 0;
                int digitalInput1 = 0;
                int digitalInput2 = 0;
                int digitalInput3 = 0;

                ret = ACSMotionSDK.acs_getPinInput(_deviceHandle, ref pin);
                ret = ACSMotionSDK.acs_getPinOutput(_deviceHandle, ref pout);
                ret = ACSMotionSDK.acs_getDigitalInput(_deviceHandle, 1, ref digitalInput1);
                ret = ACSMotionSDK.acs_getDigitalInput(_deviceHandle, 2, ref digitalInput2);
                ret = ACSMotionSDK.acs_getDigitalInput(_deviceHandle, 3, ref digitalInput3);

                MotionMonitorInfo motionMonitorInfo = new MotionMonitorInfo
                {
                    DigitalPinStatus =
                    {
                        Pin = pin,
                        POut = pout,
                        DigitalInput = digitalInput1,
                        DigitalInput2 = digitalInput2,
                        DigitalInput3 = digitalInput3
                    }
                };

                SDKMessage message = new SDKMessage(SDKAPIMode.IOStatus)
                {
                    DeviceConfiguration = motionMonitorInfo,
                    Ret = ret
                };
                OnStatusUpdate?.Invoke(message);
            }
        }

        /// <summary>Query running mode and forward to UI.</summary>
        private void ProcessGetRunningModeStatus()
        {
            lock (_lockObject)
            {
                int mode = 0;
                int ret = _aCSMotion.acs_getRunningMode(_deviceHandle, ref mode);

                SDKMessage message = new SDKMessage(SDKAPIMode.RunningMode);
                message.DeviceConfiguration.RunningMode = (RunningMode)mode;
                message.Ret = ret;
                OnStatusUpdate?.Invoke(message);
            }
        }

        /// <summary>Clear position (zero/clear depending on controller semantics).</summary>
        private void ProcessClearPosition()
        {
            lock (_lockObject)
            {
                _aCSMotion.acs_setClearPosition(_deviceHandle);
            }
        }

        /// <summary>
        /// Control task loop: processes set-commands with a small idle delay.
        /// </summary>
        private async Task RunControl(CancellationToken token)
        {
            try
            {
                while (!token.IsCancellationRequested)
                {
                    ProcessSetCommandQueue();
                    await Task.Delay(1000, token);
                }
            }
            catch (TaskCanceledException)
            {
                // Propagate graceful cancellation
            }
        }

        /// <summary>
        /// Enqueue a set (mutating) command. Optionally override the active motion profile.
        /// </summary>
        public void AddSetCommand(SDKAPIMode mode, MotionProfile profile = null)
        {
            if (profile != null)
            {
                _motionProfile = profile;
            }
            _scommandQueue.Enqueue(mode);
        }

        /// <summary>
        /// Enqueue a servo enable/disable command.
        /// </summary>
        public void SetServoEnable(bool enable)
        {
            ServoEnable = enable;
            _scommandQueue.Enqueue(SDKAPIMode.ServoEnable);
        }

        /// <summary>
        /// Enqueue a monitoring/status command.
        /// </summary>
        public void AddCommand(SDKAPIMode mode)
        {
            _mcommandQueue.Enqueue(mode);
        }

        /// <inheritdoc/>
        public void Dispose()
        {
            _cancellationTokenSource?.Dispose();
        }

        /// <summary>
        /// Begin loop motion sequence (runs on a dedicated task).
        /// </summary>
        public void StartLoopMotion(List<MotionProfile> motionProfiles)
        {
            _taskcancellationTokenSource = new CancellationTokenSource();
            _LoopTask = Task.Run(() => ProcessStartLoopMotion(motionProfiles, _taskcancellationTokenSource.Token));
        }

        /// <summary>
        /// Issue immediate emergency stop.
        /// </summary>
        public void EmergencyStop()
        {
            lock (_lockObject)
            {
                _aCSMotion.acs_setEmergencyStop(_deviceHandle);
            }
        }

        /// <summary>
        /// Helper to publish a contextual message to listeners.
        /// </summary>
        public void RelayWithContext(SDKAPIMode mode, int ret, string desc)
        {
            SDKMessage msg = new SDKMessage(_index, ret, mode, desc);
            OnStatusUpdate(msg);
        }

        /// <summary>
        /// Stop loop motion (requests cancellation and issues a slow stop).
        /// </summary>
        public async Task StopLoopMotion()
        {
            if (_taskcancellationTokenSource != null)
            {
                _taskcancellationTokenSource.Cancel();
                AddSetCommand(SDKAPIMode.StopSlow);

#if DEBUG
                Debug.WriteLine(string.Format("{0} Stop Loop", _index));
#endif
                // Optionally await _LoopTask here if desired.
            }
        }

        /// <summary>
        /// Worker that executes a list of motion profiles in a loop until canceled.
        /// Waits for In-Position before sending each incremental move.
        /// Includes simple retry logic.
        /// </summary>
        public async Task ProcessStartLoopMotion(List<MotionProfile> motionProfiles, CancellationToken cancellationToken)
        {
            while (!cancellationToken.IsCancellationRequested)
            {
                for (int i = 0; i < motionProfiles.Count; i++)
                {
                    try
                    {
                        await InposHandler.WaitForSignalAsync(cancellationToken);
                        await Task.Delay(30, cancellationToken);
                        int ret;

                        if (Inpos)
                        {
                            int retryCount = 0;
                            const int maxRetry = 10;

                            while (retryCount <= maxRetry)
                            {
                                lock (_lockObject)
                                {
                                    ret = _aCSMotion.acs_setMoveIncPos(
                                        _deviceHandle,
                                        ToInt32Saturated(motionProfiles[i].StartSpeed),
                                        ToInt32Saturated(motionProfiles[i].MaxSpeed),
                                        ToInt32Saturated(motionProfiles[i].AccelTime),
                                        ToInt32Saturated(motionProfiles[i].DecelTime),
                                        ToInt32Saturated(motionProfiles[i].Position)
                                    );
                                }

                                var desc = string.Format("{0} Device {1} condition Running", _index, i);
                                var log = string.Format("Start = {0}  MaxSpeed = {1} Accel = {2} Decel = {3}, Position = {4}, ret = {5}",
                                                        motionProfiles[i].StartSpeed,
                                                        motionProfiles[i].MaxSpeed,
                                                        motionProfiles[i].AccelTime,
                                                        motionProfiles[i].DecelTime,
                                                        motionProfiles[i].Position,
                                                        ret);

#if DEBUG
                                Debug.WriteLine(desc);
                                Debug.WriteLine(log);
#endif

                                RelayWithContext(SDKAPIMode.ConditionLoop, ret, string.Format("{0} {1}", desc, log));

                                if (ret == acs_return.AC_OK)
                                {
                                    break;
                                }
                                else
                                {
                                    retryCount++;
                                    desc = string.Format("{0} Device {1} Error {2}, Retry {3}/{4}", _index, i, ret, retryCount, maxRetry);
                                    RelayWithContext(SDKAPIMode.ConditionLoop, ret, string.Format("{0} {1}", desc, log));

                                    if (retryCount > maxRetry)
                                    {
                                        desc = string.Format("Error Condition Stop", _index, i, ret, retryCount, maxRetry);
                                        await StopLoopMotion();
                                        return;
                                    }

                                    await Task.Delay(100, cancellationToken);
                                }
                            }

                            InposHandler.Signal = false;
                        }

                        await Task.Delay(100, cancellationToken);
                    }
                    catch (OperationCanceledException)
                    {
                        Debug.WriteLine("{0} Motion process canceled.", _index);
                        break;
                    }
                    catch (Exception ex)
                    {
                        Debug.WriteLine($"Error during motion processing: {ex.Message}");
                    }
                }
            }
        }
    }

    /// <summary>
    /// Helper that manages an "in-position" signal and allows awaiting it asynchronously.
    /// </summary>
    public class SignalHandler
    {
        private bool _signal;
        private readonly object _lock = new object();
        private readonly ManualResetEventSlim _signalEvent = new ManualResetEventSlim(false);

        /// <summary>
        /// True when the condition has been met. Setting true signals waiters; setting false resets.
        /// </summary>
        public bool Signal
        {
            get
            {
                lock (_lock)
                {
                    return _signal;
                }
            }
            set
            {
                lock (_lock)
                {
                    if (value && !_signal)
                    {
                        _signalEvent.Set();
                    }
                    else if (!value)
                    {
                        _signalEvent.Reset();
                    }

                    _signal = value;
                }
            }
        }

        /// <summary>
        /// Wait asynchronously until <see cref="Signal"/> becomes true.
        /// </summary>
        public async Task WaitForSignalAsync(CancellationToken cancellationToken = default)
        {
            while (!Signal)
            {
                await Task.Run(() => _signalEvent.Wait(cancellationToken));
            }
        }
    }
}
