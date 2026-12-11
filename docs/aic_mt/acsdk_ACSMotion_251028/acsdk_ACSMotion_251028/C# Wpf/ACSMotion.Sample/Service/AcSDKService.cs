using System.Diagnostics;
using System.IO;
using ACSMotion.Sample.Common;
using ACSMotion.Sample.Enums;
using ACSMotion.Sample.Manager;
using GalaSoft.MvvmLight.Messaging;
using ACSMotion.Sample.Model;
using ACSMotion.Sample.Service;
using System;
using ACSMotion.Sample.Utility;
using Newtonsoft.Json;
using System.Collections.Generic;
using System.Threading.Tasks;
using System.Reflection;

namespace ACSMotion.Sample.Service
{
    /// <summary>
    /// High-level wrapper around the ACSMotion SDK providing device discovery,
    /// connection management, motion control, and message forwarding to the UI.
    /// </summary>
    public class AcSDKService : IAcSDKService
    {
        private IntPtr _pSdkhandle;
        private readonly object _lockObject = new object();
        private DoOnMsgResult _callbackResult;
        private ACSMotionSDK2 _acsMotion = null;
        private int _index;

        // Map: device index -> controller instance
        private Dictionary<int, MotionController> _deviceController;

        // Added: guard flag while unloading to short-circuit incoming work
        private volatile bool _isUnloading;

        public AcSDKService()
        {
            _deviceController = new Dictionary<int, MotionController>();
            _callbackResult = new DoOnMsgResult(OnMsgResult);
        }

        /// <summary>
        /// Load the native SDK and initialize the handle.
        /// </summary>
        public SDKInfo LoadSDK()
        {
            if (_isUnloading) return new SDKInfo(); // Ignore while unloading

            _acsMotion = new ACSMotionSDK2("../../acsdk/");

            ACSDK_Info info = _acsMotion.GetInfo();

            _pSdkhandle = (IntPtr)_acsMotion.acs_init("../../acsdk/", "x64", 0);
            if (_pSdkhandle != IntPtr.Zero)
            {
                Debug.WriteLine("loaded SDK");

                SDKInfo sdkinfo = new SDKInfo(
                    info.name,
                    info.description,
                    info.company,
                    info.category,
                    info.builddate,
                    info.major,
                    info.minor,
                    info.build,
                    info.patch,
                    SDKMessageStatus.LOAD
                );

                return sdkinfo;
            }
            else
            {
                return new SDKInfo();
            }
        }

        /// <summary>
        /// IAcSDKService requirement: synchronous wrapper (waits for internal async core).
        /// </summary>
        public void UnLoadSDK()
        {
            UnLoadSDKCore().GetAwaiter().GetResult();
        }

        /// <summary>
        /// Asynchronous unload (for ViewModel awaiting).
        /// </summary>
        public Task UnLoadSDKAsync()
        {
            return UnLoadSDKCore();
        }

        /// <summary>
        /// Actual unload core:
        /// Stop all controllers → DisconnectAll → Dispose/cleanup → acs_free.
        /// </summary>
        private async Task UnLoadSDKCore()
        {
            if (_isUnloading) return;
            _isUnloading = true;
            try
            {
                // 1) Stop all controllers
                List<MotionController> snapshot;
                lock (_lockObject)
                    snapshot = new List<MotionController>(_deviceController.Values);

                foreach (var c in snapshot)
                {
                    try { await c.Stop(); } catch { /* ignore */ }
                }

                // 2) Disconnect all global sockets
                try
                {
                    int rc = ACSMotionSDK.acs_DisconnectAll();
                    Debug.WriteLine(rc > 0 ? "DisconnectAll : Success" : $"DisconnectAll : Fail({rc})");
                }
                catch (Exception ex)
                {
                    Debug.WriteLine($"DisconnectAll exception: {ex.Message}");
                }

                // 3) Dispose controllers
                foreach (var c in snapshot) { try { c.Dispose(); } catch { /* ignore */ } }
                lock (_lockObject) { _deviceController.Clear(); }

                // 4) Free SDK
                try { _acsMotion?.acs_free(); }
                catch (Exception ex) { Debug.WriteLine($"acs_free exception: {ex.Message}"); }
                finally
                {
                    _acsMotion = null;
                    _pSdkhandle = IntPtr.Zero;
                }
            }
            finally
            {
                _isUnloading = false;
            }
        }

        /// <summary>
        /// Broadcast device search.
        /// </summary>
        public void Search()
        {
            if (_isUnloading || _acsMotion == null) return;
            ACSMotionSDK.acs_searchDevice(_callbackResult);
        }

        /// <summary>
        /// Callback for receiving broadcast messages.
        /// Parses the JSON and forwards messages to the Messenger only once per batch.
        /// </summary>
        private int OnMsgResult(string aJsonMsg)
        {
            try
            {
                if (_isUnloading) return acs_return.AC_OK; // Ignore during unload
                if (string.IsNullOrWhiteSpace(aJsonMsg))
                    return acs_return.AC_OK; // Never throw from callback

                using (var stringReader = new StringReader(aJsonMsg))
                using (var jsonReader = new JsonTextReader(stringReader))
                {
                    bool isCompleted = false;
                    var devices = DeviceJsonParser.ParseDevices(jsonReader, ref isCompleted);

                    var msg = new SDKMessage(SDKAPIMode.Search);
                    if (devices != null)
                    {
                        foreach (var d in devices)
                            msg.DeviceInfos.Add(d);
                    }

                    // Send exactly once
                    Messenger.Default.Send(msg);

                    // Scan completion signal (ViewModel waits for "finish")
                    if (isCompleted)
                    {
                        Messenger.Default.Send(new SDKMessage(SDKAPIMode.Search)
                        {
                            Description = "finish"
                        });
                    }
                }

                return acs_return.AC_OK;
            }
            catch (Exception ex)
            {
                Debug.WriteLine($"OnMsgResult error: {ex}");
                return acs_return.AC_ERROR_FAIL; // Do not throw out of the callback
            }
        }

        /// <summary>
        /// Create and register a motion controller and wire up handlers in the SDK.
        /// </summary>
        public int AddDevice(string ipAddress, int port, int index)
        {
            if (_isUnloading || _acsMotion == null) return acs_return.AC_ERROR_FAIL;

            int rvalue = acs_return.AC_ERROR_FAIL;

            MotionController controller;
            if (!_deviceController.TryGetValue(index, out controller))
            {
                IntPtr handle = _acsMotion.acs_addDevice();
                controller = new MotionController(handle, index, _acsMotion);
                controller.IPAddress = ipAddress;
                controller.Port = port;
                controller.OnStatusUpdate += OnMonitorInfoReceived;
                _deviceController.Add(index, controller);
            }
            else
            {
                // Update properties on reconnect
                controller.IPAddress = ipAddress;
                controller.Port = port;
            }

            rvalue = acs_return.AC_OK;
            return rvalue;
        }

        /// <summary>
        /// Request device information (async via controller queue).
        /// </summary>
        public void GetDriverInfo(int index)
        {
            if (_isUnloading) return;
            _deviceController.TryGetValue(index, out MotionController motionController);
            motionController?.AddCommand(SDKAPIMode.GetDriverInfo);
        }

        /// <summary>
        /// Connect to a device by index (starts monitoring on success).
        /// </summary>
        public int Connect(int index)
        {
            if (_isUnloading || _acsMotion == null) return acs_return.AC_ERROR_FAIL;

            int ret = acs_return.AC_ERROR_FAIL;

            MotionController deviceHandle;
            _deviceController.TryGetValue(index, out deviceHandle);
            if (deviceHandle != null)
            {
                ret = deviceHandle.Connect();

                if (ret == acs_return.AC_OK)
                {
                    deviceHandle.IsDisconnecting = false;
                    deviceHandle.Start();
                }
            }
            return ret;
        }

        /// <summary>
        /// After receiving monitor info via callback, forward only selected axis to the UI.
        /// </summary>
        public void OnMonitorInfoReceived(SDKMessage message)
        {
            if (_isUnloading) return;

            lock (_lockObject)
            {
                if (message.Index == _index || message.Mode == SDKAPIMode.ConditionLoop)
                {
                    Messenger.Default.Send(message);
                }
            }
        }

        /// <summary>
        /// Connect on a background thread (native call may block).
        /// </summary>
        public Task<int> ConnectAsync(int index)
        {
            if (_isUnloading || _acsMotion == null)
                return Task.FromResult(acs_return.AC_ERROR_FAIL);

            MotionController deviceHandle;
            if (!_deviceController.TryGetValue(index, out deviceHandle) || deviceHandle == null)
                return Task.FromResult(acs_return.AC_ERROR_FAIL);

            return Task.Run(() =>
            {
                int ret = deviceHandle.Connect();              // Native blocking → run in background
                if (ret == acs_return.AC_OK)
                {
                    deviceHandle.IsDisconnecting = false;
                    deviceHandle.Start();                      // Start monitoring
                }
                return ret;
            });
        }

        /// <summary>
        /// Disconnect on a background thread (waits briefly for Stop).
        /// </summary>
        public Task<int> DisconnectAsync(int index)
        {
            MotionController deviceHandle;
            if (!_deviceController.TryGetValue(index, out deviceHandle) || deviceHandle == null)
                return Task.FromResult(acs_return.AC_ERROR_FAIL);

            deviceHandle.IsDisconnecting = true;

            var stopTask = deviceHandle.Stop();

            return Task.Run(() =>
            {
                int ret;
                try
                {
                    ret = deviceHandle.Disconnect();
                }
                catch
                {
                    ret = acs_return.AC_ERROR_FAIL;
                }

                try
                {
                    stopTask?.Wait(2000);
                }
                catch { }

                return ret;
            });
        }

        /// <summary>
        /// Disconnect a single device (synchronous; waits briefly for Stop).
        /// </summary>
        public int Disconnect(int index)
        {
            int ret = acs_return.AC_ERROR_FAIL;
            MotionController deviceHandle;
            if (!_deviceController.TryGetValue(index, out deviceHandle) || deviceHandle == null)
                return ret;

            deviceHandle.IsDisconnecting = true;

            try { deviceHandle.Stop().Wait(2000); } catch { }

            ret = deviceHandle.Disconnect();
            return ret;
        }

        /// <summary>
        /// Disconnect all devices via SDK global call.
        /// </summary>
        public int DisconnectAll()
        {
            lock (_lockObject)
            {
                try
                {
                    int rc = ACSMotionSDK.acs_DisconnectAll();
                    Debug.WriteLine(rc > 0 ? "DisconnectAll : Success" : $"DisconnectAll : Fail({rc})");
                    return rc;
                }
                catch (Exception ex)
                {
                    Debug.WriteLine($"DisconnectAll exception: {ex.Message}");
                    return acs_return.AC_ERROR_FAIL;
                }
            }
        }

        /// <summary>
        /// Send a "Stop (slow)" command to the controller.
        /// </summary>
        public void StopMovement(int index)
        {
            _deviceController.TryGetValue(index, out MotionController deviceHandle);
            deviceHandle?.AddSetCommand(SDKAPIMode.StopSlow);
        }

        /// <summary>
        /// Emergency stop.
        /// </summary>
        public void EmergencyStop(int index)
        {
            _deviceController.TryGetValue(index, out MotionController deviceHandle);
            deviceHandle?.AddSetCommand(SDKAPIMode.EmgStop);
        }

        /// <summary>
        /// Set current selected index and (re)start/stop monitoring depending on connection state.
        /// </summary>
        public void SetIndex(int index, bool connect)
        {
            _index = index;
            _deviceController.TryGetValue(index, out MotionController deviceHandle);

            if (deviceHandle == null) return;

            if (!connect)
                deviceHandle.Stop();
            else if (deviceHandle.CurrentState == DeviceState.Stopped)
                deviceHandle.Start();
        }

        /// <summary>
        /// Enable/disable servo.
        /// </summary>
        public void SetServoEnable(int index, bool enable)
        {
            if (_deviceController.TryGetValue(index, out MotionController controller))
            {
                controller.SetServoEnable(enable);
            }
        }

        /// <summary>
        /// Set CCW move with profile.
        /// </summary>
        public void SetCCW(int index, MotionProfile motionProfile)
        {
            _deviceController.TryGetValue(index, out MotionController controller);
            controller?.AddSetCommand(SDKAPIMode.MoveCCW, motionProfile);
        }

        /// <summary>
        /// Start CCW jog.
        /// </summary>
        public void StartCCWJog(int index, MotionProfile motionProfile)
        {
            _deviceController.TryGetValue(index, out MotionController controller);
            controller?.AddSetCommand(SDKAPIMode.MoveCCW, motionProfile);
        }

        /// <summary>
        /// Stop CCW jog.
        /// </summary>
        public void StopCCWJog(int index)
        {
            _deviceController.TryGetValue(index, out MotionController controller);
            controller?.AddSetCommand(SDKAPIMode.StopSlow);
        }

        /// <summary>
        /// Start CW jog.
        /// </summary>
        public void StartCWJog(int index, MotionProfile profile)
        {
            _deviceController.TryGetValue(index, out MotionController controller);
            controller?.AddSetCommand(SDKAPIMode.MoveCW, profile);
        }

        /// <summary>
        /// Stop CW jog.
        /// </summary>
        public void StopCWJog(int index)
        {
            _deviceController.TryGetValue(index, out MotionController controller);
            controller?.AddSetCommand(SDKAPIMode.StopSlow);
        }

        /// <summary>
        /// Set CW move with profile.
        /// </summary>
        public void SetCW(int index, MotionProfile configuration)
        {
            _deviceController.TryGetValue(index, out MotionController controller);
            controller?.AddSetCommand(SDKAPIMode.MoveCW, configuration);
        }

        /// <summary>
        /// Set absolute move.
        /// </summary>
        public void SetAbsMove(int index, MotionProfile profile)
        {
            _deviceController.TryGetValue(index, out MotionController controller);
            controller?.AddSetCommand(SDKAPIMode.AbsPos, profile);
        }

        /// <summary>
        /// Clear position.
        /// </summary>
        public void ClearPosition(int index)
        {
            _deviceController.TryGetValue(index, out MotionController controller);
            controller?.AddCommand(SDKAPIMode.ClearPosition);
        }

        /// <summary>
        /// Alarm reset.
        /// </summary>
        public void AlramReset(int index)
        {
            _deviceController.TryGetValue(index, out MotionController controller);
            controller?.AddCommand(SDKAPIMode.AlarmReset);
        }

        /// <summary>
        /// Reset device.
        /// </summary>
        public void Reset(int index)
        {
            _deviceController.TryGetValue(index, out MotionController controller);
            controller?.AddCommand(SDKAPIMode.Reset);
        }

        /// <summary>
        /// Set incremental move.
        /// </summary>
        public void SetIncsMove(int index, MotionProfile motionProfile)
        {
            _deviceController.TryGetValue(index, out MotionController controller);
            controller?.AddSetCommand(SDKAPIMode.IncPos, motionProfile);
        }

        /// <summary>
        /// Get alarm status.
        /// </summary>
        public void GetAlarmStatus(int index)
        {
            if (_deviceController.TryGetValue(index, out var c))
                c.AddCommand(SDKAPIMode.AlarmSatus);
        }

        /// <summary>
        /// Get IO status.
        /// </summary>
        public void GetIOStatus(int index)
        {
            if (_deviceController.TryGetValue(index, out var c))
                c.AddCommand(SDKAPIMode.IOStatus);
        }

        /// <summary>
        /// Get running mode.
        /// </summary>
        public void GetRunningMode(int index)
        {
            if (_deviceController.TryGetValue(index, out var c))
                c.AddCommand(SDKAPIMode.RunningMode);
        }

        /// <summary>
        /// Execute homing move with the provided profile.
        /// </summary>
        public void GoHomePosition(int index, MotionProfile motionProfile)
        {
            _deviceController.TryGetValue(index, out MotionController controller);
            controller?.AddSetCommand(SDKAPIMode.GoHome, motionProfile);
        }

        /// <summary>
        /// Start looped motion sequence.
        /// </summary>
        public void StartLoopMotion(int index, List<MotionProfile> motionProfiles)
        {
            _deviceController.TryGetValue(index, out MotionController controller);
            controller?.StartLoopMotion(motionProfiles);
        }

        /// <summary>
        /// Stop looped motion sequence.
        /// </summary>
        public void StopLoopMotion(int index)
        {
            _deviceController.TryGetValue(index, out MotionController controller);
            controller?.StopLoopMotion();
        }
    }
}
