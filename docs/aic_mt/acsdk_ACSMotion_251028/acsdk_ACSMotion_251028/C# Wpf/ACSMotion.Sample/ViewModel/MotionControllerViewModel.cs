using GalaSoft.MvvmLight;
using GalaSoft.MvvmLight.CommandWpf;
using GalaSoft.MvvmLight.Messaging;
using System.Collections.ObjectModel;
using System.Windows.Input;
using ACSMotion.Sample.Service;
using ACSMotion.Sample.Common;
using ACSMotion.Sample.Enums;
using System.ComponentModel;
using ACSMotion.Sample.Model;
using ACSMotion.Sample.Manager;
using ACSMotion.Sample.View;
using System;
using System.Collections.Generic;
using System.Linq;
using System.Windows.Threading;
using CommonServiceLocator;
using System.Windows;
using System.Threading.Tasks;

namespace ACSMotion.Sample.ViewModel
{
    /// <summary>
    /// ViewModel that orchestrates SDK load/unload, device discovery/connection,
    /// motion commands, and UI state for a single motion controller.
    /// </summary>
    public class MotionControllerViewModel : ViewModelBase, INotifyPropertyChanged
    {
        private readonly IAcSDKService _sdkService;

        private IntPtr mpSdkhandle;
        private ACSMotionSDK2 acsMotion = null;
        private DeviceManager _deviceManager;

        // Safe ranges and UI limits
        private static readonly long INT32_MIN = int.MinValue;
        private static readonly long INT32_MAX = int.MaxValue;
        private const int SPEED_MAX_LIMIT = 1_000_000;
        private const int TIME_MAX_LIMIT = 1_000_000;
        private const int POS_MAX_LIMIT = 2_147_483_647;

        private readonly HashSet<string> _currentScanIps = new HashSet<string>();

        private MotionProfile _lastGoodProfile;
        private bool _isUnloading;

        /// <summary>
        /// Profiles used for looped motion UI.
        /// </summary>
        public ObservableCollection<MotionProfile> LoopMotionProfiles { get; set; } = new ObservableCollection<MotionProfile>();

        // Internal members for search UX
        private DispatcherTimer _searchTimer;
        private bool _isSearching;
        private bool _searchStarted;

        private string _lastSelectedIp;
        /// <summary>Last selected device IP to restore selection after scans.</summary>
        public string LastSelectedIp
        {
            get => _lastSelectedIp;
            set => Set(ref _lastSelectedIp, value);
        }

        #region UI Binding Property

        /// <summary>
        /// Selected device from the device list (bound to UI).
        /// </summary>
        public DeviceInfo _selectedDevice;
        public DeviceInfo SelectedDevice
        {
            get => _selectedDevice;
            set
            {
                if (Set(ref _selectedDevice, value))
                {
                    LastSelectedIp = value?.Property?.Ip;

                    if (value != null)
                    {
                        ChangedSeletecItem();
                    }
                    RaiseCanExecutes();
                }
            }
        }

        /// <summary>
        /// Live status/configuration pulled from SDK callbacks (bound to UI).
        /// </summary>
        private MotionMonitorInfo _motionMonitor;
        public MotionMonitorInfo MotionMonitor
        {
            get => _motionMonitor;
            set => Set(ref _motionMonitor, value);
        }

        /// <summary>
        /// Current motion profile settings (bound to UI inputs).
        /// </summary>
        private MotionProfile _motionProfile;
        public MotionProfile MotionProfile
        {
            get => _motionProfile;
            set => Set(ref _motionProfile, value);
        }

        private GoHomeMode _homeSelected;

        /// <summary>UI list of available homing modes.</summary>
        public ObservableCollection<GoHomeMode> HomeModeEnumValues { get; set; }

        /// <summary>Selected homing mode in the UI.</summary>
        public GoHomeMode HomeSelected
        {
            get => _homeSelected;
            set => Set(ref _homeSelected, value);
        }

        /// <summary>
        /// True when the SDK is loaded; enables UI.
        /// </summary>
        private bool _isSDKLoad = false;
        public bool IsSDKLoad
        {
            get => _isSDKLoad;
            set
            {
                if (Set(ref _isSDKLoad, value))
                {
                    // Update button states
                    RaiseCanExecutes();
                }
            }
        }

        private bool _isConnecting;
        /// <summary>Shows in-progress connection attempt.</summary>
        public bool IsConnecting
        {
            get => _isConnecting;
            set { Set(ref _isConnecting, value); RaiseCanExecutes(); }
        }

        /// <summary>
        /// Discovered devices via broadcast scan.
        /// </summary>
        public ObservableCollection<DeviceInfo> SearchDeviceInfos { get; set; }

        /// <summary>
        /// Command/diagnostic log lines.
        /// </summary>
        public ObservableCollection<string> CommandLogs { get; set; }

        /// <summary>
        /// SDK metadata after load.
        /// </summary>
        private SDKInfo _sdkinfo;
        public SDKInfo SDKInfo
        {
            get => _sdkinfo;
            set => Set(ref _sdkinfo, value);
        }

        /// <summary>
        /// True if servo is enabled (bound to UI).
        /// </summary>
        private bool _servoEnable;
        public bool ServoEnable
        {
            get => _servoEnable;
            set
            {
                if (Set(ref _servoEnable, value))
                {
                    OnSetServoEnable();
                }
            }
        }

        // Commands
        public ICommand SDKLoadCommand { get; private set; }
        public ICommand ConnectCommand { get; private set; }
        public ICommand SearchCommand { get; private set; }
        public ICommand StopMovementCommand { get; private set; }
        public ICommand CWJogMouseUPCommand { get; private set; }
        public ICommand CWJogMouseDownCommand { get; private set; }
        public ICommand CCWJogMouseUPCommand { get; private set; }
        public ICommand CCWJogMouseDownCommand { get; private set; }
        public ICommand CCWCommand { get; private set; }
        public ICommand CWSetCommand { get; private set; }
        public ICommand StopSlowCommand { get; private set; }
        public ICommand EmergencyStopCommand { get; private set; }
        public ICommand AbsPosCommand { get; private set; }
        public ICommand IncsPosCommand { get; private set; }
        public ICommand ClearPositionCommand { get; private set; }
        public ICommand AlramResetCommand { get; private set; }
        public ICommand ResetCommand { get; private set; }
        public ICommand GoHomeCommand { get; private set; }
        public ICommand GetAlarmSatusCommand { get; private set; }
        public ICommand GetIOStatusCommand { get; private set; }
        public ICommand GetRunningModeCommand { get; private set; }
        public ICommand GetDeviceInfo { get; private set; }
        public ICommand StartLoopMotion { get; private set; }
        public ICommand StopLoopMotion { get; private set; }
        public ICommand AddLoopMotion { get; private set; }
        public ICommand DeleteLoopMotion { get; private set; }
        public ICommand ServoCommand { get; private set; }
        #endregion

        // Clone profile (create new instance to force UI refresh)
        private static MotionProfile CloneProfile(MotionProfile p)
        {
            if (p == null) return null;
            return new MotionProfile
            {
                MaxSpeed = p.MaxSpeed,
                StartSpeed = p.StartSpeed,
                AccelTime = p.AccelTime,
                DecelTime = p.DecelTime,
                Position = p.Position,
                GoHomeMode = p.GoHomeMode
            };
        }

        // Snapshot the current profile as last-known-good
        private void SaveLastGoodProfile()
        {
            _lastGoodProfile = CloneProfile(MotionProfile);
        }

        // Revert to last-known-good (assign a fresh instance to trigger UI updates)
        private void RevertToLastGoodProfile()
        {
            if (_lastGoodProfile == null) return;
            MotionProfile = CloneProfile(_lastGoodProfile); // through setter for UI binding
        }

        /// <summary>
        /// DI entry point / default constructor.
        /// Registers for SDK messages, sets up commands/collections, and primes search timer.
        /// </summary>
        public MotionControllerViewModel()
        {
            Messenger.Default.Register<SDKMessage>(this, OnReceiveSDKMessage);

            _sdkService = new AcSDKService();
            _deviceManager = new DeviceManager();

            InitializeCommands();
            InitializeCollections();

            _searchTimer = new DispatcherTimer
            {
                Interval = TimeSpan.FromSeconds(2)
            };
            _searchTimer.Tick += (s, e) => TryStartSearchNow();
        }

        /// <summary>
        /// Attempt to start a network search immediately (used by debounce timer).
        /// </summary>
        private void TryStartSearchNow()
        {
            try { _searchTimer.Stop(); } catch { }
            if (_searchStarted) return;

            _searchStarted = true;
            if (_sdkService != null)
            {
                _sdkService.Search();
                AddCommadLog("Search started");
            }
        }

        /// <summary>
        /// Initialize observable collections and defaults.
        /// </summary>
        private void InitializeCollections()
        {
            CommandLogs = new ObservableCollection<string>();
            SearchDeviceInfos = new ObservableCollection<DeviceInfo>();
            _motionProfile = new MotionProfile();

            HomeModeEnumValues = new ObservableCollection<GoHomeMode>(
               (GoHomeMode[])Enum.GetValues(typeof(GoHomeMode))
           );

            SaveLastGoodProfile();
        }

        /// <summary>
        /// Initialize commands and their CanExecute rules.
        /// </summary>
        private void InitializeCommands()
        {
            SDKLoadCommand = new RelayCommand(OnLoadSDK);

            ConnectCommand = new RelayCommand(
                async () => await OnConnectAsync(),
                () => CanUseSdk() && SelectedDevice != null && !IsConnecting
            );

            SearchCommand = new RelayCommand(
                OnSearch,
                () => CanUseSdk() && !IsAnyDeviceConnected()
            );

            StopMovementCommand = new RelayCommand(OnStopMovement, () => CanRunMotion());
            CWJogMouseUPCommand = new RelayCommand(OnCWJogMouseUp, () => CanRunMotion());
            CWJogMouseDownCommand = new RelayCommand(OnCWJogMouseDown, () => CanRunMotion());
            CCWJogMouseUPCommand = new RelayCommand(OnCCWJogMouseUp, () => CanRunMotion());
            CCWJogMouseDownCommand = new RelayCommand(OnCCWJogMouseDown, () => CanRunMotion());
            CCWCommand = new RelayCommand(OnSetCCW, () => CanRunMotion());
            CWSetCommand = new RelayCommand(OnSetCW, () => CanRunMotion());
            StopSlowCommand = new RelayCommand(OnStopMovement, () => CanRunMotion());
            EmergencyStopCommand = new RelayCommand(OnEmergencyStop, () => CanRunMotion());
            AbsPosCommand = new RelayCommand(OnAbsPosMove, () => CanRunMotion());
            IncsPosCommand = new RelayCommand(OnIncsPosition, () => CanRunMotion());
            ClearPositionCommand = new RelayCommand(OnClearPosition, () => CanRunMotion());
            AlramResetCommand = new RelayCommand(OnAlramReset, () => CanRunMotion());
            ResetCommand = new RelayCommand(OnReset, () => CanRunMotion());
            GoHomeCommand = new RelayCommand(OnGoHome, () => CanRunMotion());
            GetAlarmSatusCommand = new RelayCommand(OnGetAlarmSatus, () => CanRunMotion());
            GetIOStatusCommand = new RelayCommand(OnGetIOStatus, () => CanRunMotion());
            GetRunningModeCommand = new RelayCommand(OnGetRunningMode, () => CanRunMotion());
            StartLoopMotion = new RelayCommand(OnStartLoopMotion, () => CanRunMotion());
            StopLoopMotion = new RelayCommand(OnStopLoopMotion, () => CanRunMotion());
            AddLoopMotion = new RelayCommand(OnAddLoopMotion, () => CanUseSdk());
            DeleteLoopMotion = new RelayCommand(OnDeleteLoopMotion, () => CanUseSdk());
            ServoCommand = new RelayCommand(OnSetServoEnable, () => CanRunMotion());
        }

        /// <summary>
        /// Connect/disconnect handler for Connect button (async).
        /// </summary>
        private async Task OnConnectAsync()
        {
            if (!IsSDKLoad || _sdkService == null || SelectedDevice == null)
                return;

            if (!SelectedDevice.IsConnected)
                await DeviceConnectionAsync();     // connect
            else
                await DeviceDisconnectionAsync();  // disconnect
        }

        /// <summary>
        /// Async connect flow with UI feedback and error handling.
        /// </summary>
        private async Task DeviceConnectionAsync()
        {
            if (!IsSDKLoad || _sdkService == null || SelectedDevice == null) return;
            if (IsConnecting) return;

            IsConnecting = true; // guards UI
            try
            {
                string ip = SelectedDevice.Property.Ip;

                int index = AssignNumber(ip);

                _sdkService.AddDevice(ip, SelectedDevice.Property.Port, index);

                int ret;
                var svc = _sdkService as AcSDKService;
                if (svc != null)
                    ret = await svc.ConnectAsync(index);
                else
                    ret = await Task.Run(() => _sdkService.Connect(index));

                if (ret > 0)
                {
                    _sdkService.SetIndex(index, true);
                }

                ProcessConnectionResult(ret, ip, index);
            }
            finally
            {
                IsConnecting = false; // release guard
            }
        }

        /// <summary>
        /// Async disconnect flow with optimistic UI update.
        /// </summary>
        private async Task DeviceDisconnectionAsync()
        {
            if (_sdkService == null || SelectedDevice == null) return;

            string ip = SelectedDevice.Property.Ip;
            int index = DeviceManager.Instance.GetIndex(ip);

            // Optimistic UI update for immediate feedback
            DeviceManager.Instance.UpdateConnectionStatus(index, false);
            UpdateDeviceConnectionStatus(ip, false);
            AddCommadLog("Disconnect (requested)", ip);

            var svc = _sdkService as AcSDKService;
            int ret = acs_return.AC_ERROR_FAIL;

            if (svc != null)
                ret = await svc.DisconnectAsync(index);
            else
                ret = await Task.Run(() => _sdkService.Disconnect(index));

            AddCommadLog(ret > 0 ? "Disconnect : Success" : string.Format("Disconnect : Fail({0})", ret), ip);

            RaiseCanExecutes();
        }

        /// <summary>
        /// Validate motion profile and show a warning if invalid. Restores last good on failure.
        /// </summary>
        private bool ValidateAndWarn(MotionProfile p)
        {
            string reason = null;

            if (p == null)
                reason = "Motion profile is empty.";
            else if (p.MaxSpeed <= 0)
                reason = "MaxSpeed must be a positive number.";
            else if (p.StartSpeed < 0)
                reason = "StartSpeed cannot be negative.";
            else if (p.StartSpeed > p.MaxSpeed)
                reason = "StartSpeed cannot exceed MaxSpeed.";
            else if (p.AccelTime <= 0)
                reason = "AccelTime must be a positive number.";
            else if (p.DecelTime <= 0)
                reason = "DecelTime must be a positive number.";

            // Int32 safe range
            else if (p.StartSpeed < INT32_MIN || p.StartSpeed > INT32_MAX
                  || p.MaxSpeed < INT32_MIN || p.MaxSpeed > INT32_MAX
                  || p.AccelTime < INT32_MIN || p.AccelTime > INT32_MAX
                  || p.DecelTime < INT32_MIN || p.DecelTime > INT32_MAX
                  || p.Position < INT32_MIN || p.Position > INT32_MAX)
                reason = "One or more values exceed the supported 32-bit range for this device interface.";

            // UI upper bounds
            else if (p.MaxSpeed > SPEED_MAX_LIMIT || p.StartSpeed > SPEED_MAX_LIMIT)
                reason = $"Speed is too large. Please use a value ≤ {SPEED_MAX_LIMIT}.";
            else if (p.AccelTime > TIME_MAX_LIMIT || p.DecelTime > TIME_MAX_LIMIT)
                reason = $"Time value is too large. Please use a value ≤ {TIME_MAX_LIMIT}.";

            if (reason != null)
            {
                App.Current?.Dispatcher.Invoke(() =>
                {
                    MessageBox.Show(reason, "Invalid Motion Parameters",
                                    MessageBoxButton.OK, MessageBoxImage.Warning);
                });

                // Revert immediately to the last known good
                RevertToLastGoodProfile();
                return false;
            }

            // Save on success
            SaveLastGoodProfile();
            return true;
        }

        /// <summary>
        /// Validate a list of profiles; shows a message pointing to failing item.
        /// </summary>
        private bool ValidateAndWarn(IEnumerable<MotionProfile> profiles)
        {
            int i = 0;
            foreach (var p in profiles)
            {
                if (!ValidateAndWarn(p))
                {
                    App.Current?.Dispatcher.Invoke(() =>
                    {
                        MessageBox.Show(
                            $"Please check item #{i + 1} in the loop list.",
                            "Invalid Motion Parameters",
                            MessageBoxButton.OK,
                            MessageBoxImage.Warning
                        );
                    });
                    return false;
                }
                i++;
            }
            return true;
        }

        /// <summary>Re-evaluates all command CanExecute states.</summary>
        private void RaiseCanExecutes()
        {
            (ConnectCommand as RelayCommand)?.RaiseCanExecuteChanged();
            (SearchCommand as RelayCommand)?.RaiseCanExecuteChanged();

            (StopMovementCommand as RelayCommand)?.RaiseCanExecuteChanged();
            (CWJogMouseUPCommand as RelayCommand)?.RaiseCanExecuteChanged();
            (CWJogMouseDownCommand as RelayCommand)?.RaiseCanExecuteChanged();
            (CCWJogMouseUPCommand as RelayCommand)?.RaiseCanExecuteChanged();
            (CCWJogMouseDownCommand as RelayCommand)?.RaiseCanExecuteChanged();
            (CCWCommand as RelayCommand)?.RaiseCanExecuteChanged();
            (CWSetCommand as RelayCommand)?.RaiseCanExecuteChanged();
            (StopSlowCommand as RelayCommand)?.RaiseCanExecuteChanged();
            (EmergencyStopCommand as RelayCommand)?.RaiseCanExecuteChanged();
            (AbsPosCommand as RelayCommand)?.RaiseCanExecuteChanged();
            (IncsPosCommand as RelayCommand)?.RaiseCanExecuteChanged();
            (ClearPositionCommand as RelayCommand)?.RaiseCanExecuteChanged();
            (AlramResetCommand as RelayCommand)?.RaiseCanExecuteChanged();
            (ResetCommand as RelayCommand)?.RaiseCanExecuteChanged();
            (GoHomeCommand as RelayCommand)?.RaiseCanExecuteChanged();
            (GetAlarmSatusCommand as RelayCommand)?.RaiseCanExecuteChanged();
            (GetIOStatusCommand as RelayCommand)?.RaiseCanExecuteChanged();
            (GetRunningModeCommand as RelayCommand)?.RaiseCanExecuteChanged();
            (StartLoopMotion as RelayCommand)?.RaiseCanExecuteChanged();
            (StopLoopMotion as RelayCommand)?.RaiseCanExecuteChanged();
            (AddLoopMotion as RelayCommand)?.RaiseCanExecuteChanged();
            (DeleteLoopMotion as RelayCommand)?.RaiseCanExecuteChanged();
            (ServoCommand as RelayCommand)?.RaiseCanExecuteChanged();
        }

        /// <summary>Request device info via SDK (async callback delivers results).</summary>
        public void OnGetDeviceinfo()
        {
            var index = DeviceManager.Instance.GetIndex(SelectedDevice?.Property?.Ip);
            if (_sdkService != null && index >= 0)
            {
                _sdkService.GetDriverInfo(index);
            }
        }

        /// <summary>Start looped motion sequence with current list.</summary>
        public void OnStartLoopMotion()
        {
            if (SelectedDevice == null) return;
            if (!ValidateAndWarn(LoopMotionProfiles)) return;
            var index = DeviceManager.Instance.GetIndex(SelectedDevice.Property.Ip);
            List<MotionProfile> motionProfiles = LoopMotionProfiles.ToList();

            _sdkService.StartLoopMotion(index, motionProfiles);
        }

        /// <summary>Add a new default motion profile to the loop list.</summary>
        public void OnAddLoopMotion()
        {
            LoopMotionProfiles.Add(new MotionProfile());
        }

        /// <summary>Remove last motion profile from the loop list.</summary>
        public void OnDeleteLoopMotion()
        {
            if (LoopMotionProfiles.Count == 0) return;
            LoopMotionProfiles.RemoveAt(LoopMotionProfiles.Count - 1);
        }

        /// <summary>Stop the looped motion sequence.</summary>
        public void OnStopLoopMotion()
        {
            if (SelectedDevice == null) return;
            var index = DeviceManager.Instance.GetIndex(SelectedDevice.Property.Ip);
            _sdkService.StopLoopMotion(index);
        }

        /// <summary>Execute homing with current profile and selected mode.</summary>
        private void OnGoHome()
        {
            if (SelectedDevice == null) return;
            var index = DeviceManager.Instance.GetIndex(SelectedDevice.Property.Ip);
            MotionProfile.GoHomeMode = HomeSelected;
            _sdkService.GoHomePosition(index, MotionProfile);
        }

        /// <summary>Query alarm status.</summary>
        private void OnGetAlarmSatus()
        {
            if (SelectedDevice == null) return;
            var index = DeviceManager.Instance.GetIndex(SelectedDevice.Property.Ip);
            _sdkService.GetAlarmStatus(index);
        }

        /// <summary>Query IO status.</summary>
        private void OnGetIOStatus()
        {
            if (SelectedDevice == null) return;
            var index = DeviceManager.Instance.GetIndex(SelectedDevice.Property.Ip);
            _sdkService.GetIOStatus(index);
        }

        /// <summary>Query running mode.</summary>
        private void OnGetRunningMode()
        {
            if (SelectedDevice == null) return;
            var index = DeviceManager.Instance.GetIndex(SelectedDevice.Property.Ip);
            _sdkService.GetRunningMode(index);
        }

        /// <summary>Incremental move using current profile.</summary>
        private void OnIncsPosition()
        {
            if (SelectedDevice == null) return;
            if (!ValidateAndWarn(MotionProfile)) return;
            var index = DeviceManager.Instance.GetIndex(SelectedDevice.Property.Ip);
            _sdkService.SetIncsMove(index, MotionProfile);
        }

        /// <summary>Device reset.</summary>
        private void OnReset()
        {
            if (SelectedDevice == null) return;
            var index = DeviceManager.Instance.GetIndex(SelectedDevice.Property.Ip);
            _sdkService.Reset(index);
        }

        /// <summary>Alarm reset.</summary>
        private void OnAlramReset()
        {
            if (SelectedDevice == null) return;
            var index = DeviceManager.Instance.GetIndex(SelectedDevice.Property.Ip);
            _sdkService.AlramReset(index);
        }

        /// <summary>
        /// Subscriber for messages published by the SDK service.
        /// Updates UI and logs based on message mode.
        /// </summary>
        private void OnReceiveSDKMessage(SDKMessage message)
        {
            string ip = GetDeviceIp();

            switch (message.Mode)
            {
                case SDKAPIMode.None:
                    break;

                case SDKAPIMode.Search:
                    HandleSearchMode(message);

                    var desc = message.Description == null ? null : message.Description.Trim();
                    if (!string.IsNullOrEmpty(desc) &&
                        desc.Equals("finish", StringComparison.OrdinalIgnoreCase))
                    {
                        try { _searchTimer.Stop(); } catch { }
                        _isSearching = false;
                        _searchStarted = false;
                        AddCommadLog("Search completed", GetDeviceIp());

                        App.Current.Dispatcher.Invoke(() =>
                        {
                            // Keep only devices seen in this scan
                            for (int i = SearchDeviceInfos.Count - 1; i >= 0; i--)
                            {
                                var ipToCheck = (SearchDeviceInfos[i] != null && SearchDeviceInfos[i].Property != null)
                                                ? SearchDeviceInfos[i].Property.Ip
                                                : null;
                                if (string.IsNullOrEmpty(ipToCheck) || !_currentScanIps.Contains(ipToCheck))
                                {
                                    SearchDeviceInfos.RemoveAt(i);
                                }
                            }
                            _currentScanIps.Clear();

                            // Update connection flags from DeviceManager
                            foreach (var d in SearchDeviceInfos)
                            {
                                if (d == null || d.Property == null) continue;
                                var idx = DeviceManager.Instance.GetIndex(d.Property.Ip);
                                d.IsConnected = (idx >= 0) && DeviceManager.Instance.GetStatus(idx);
                            }

                            // Restore selection when possible
                            if (!string.IsNullOrEmpty(LastSelectedIp))
                            {
                                var found = SearchDeviceInfos.FirstOrDefault(d => d != null && d.Property != null && d.Property.Ip == LastSelectedIp);
                                if (found != null) SelectedDevice = found;
                            }
                            if (SelectedDevice == null)
                            {
                                var fallback = SearchDeviceInfos.FirstOrDefault(d => d != null && d.IsConnected)
                                               ?? SearchDeviceInfos.FirstOrDefault();
                                if (fallback != null) SelectedDevice = fallback;
                            }

                            (ConnectCommand as RelayCommand)?.RaiseCanExecuteChanged();
                            (SearchCommand as RelayCommand)?.RaiseCanExecuteChanged();
                        });
                    }
                    break;

                case SDKAPIMode.GetServo:
                    if (message.DeviceConfiguration != null)
                    {
                        ServoEnable = message.DeviceConfiguration.ServoEnable;
                    }
                    break;

                case SDKAPIMode.Monitoring:
                    HandleMonitoringMode(message);
                    break;

                case SDKAPIMode.AlarmSatus:
                    App.Current.Dispatcher.Invoke(() =>
                    {
                        MotionMonitor.AlramStatus.Alram = message.DeviceConfiguration.AlramStatus.Alram;
                        MotionMonitor.AlramStatus.Warring = message.DeviceConfiguration.AlramStatus.Warring;
                    });
                    break;

                case SDKAPIMode.IOStatus:
                    App.Current.Dispatcher.Invoke(() =>
                    {
                        MotionMonitor.DigitalPinStatus.POut = message.DeviceConfiguration.DigitalPinStatus.POut;
                        MotionMonitor.DigitalPinStatus.Pin = message.DeviceConfiguration.DigitalPinStatus.Pin;
                        MotionMonitor.DigitalPinStatus.DigitalInput = message.DeviceConfiguration.DigitalPinStatus.DigitalInput;
                        MotionMonitor.DigitalPinStatus.DigitalInput2 = message.DeviceConfiguration.DigitalPinStatus.DigitalInput2;
                        MotionMonitor.DigitalPinStatus.DigitalInput3 = message.DeviceConfiguration.DigitalPinStatus.DigitalInput3;
                    });
                    break;

                case SDKAPIMode.RunningMode:
                    App.Current.Dispatcher.Invoke(() =>
                    {
                        MotionMonitor.RunningMode = message.DeviceConfiguration.RunningMode;
                    });
                    break;

                case SDKAPIMode.ConditionLoop:
                    AddCommadLog(message.Description, ip);
                    break;

                case SDKAPIMode.ServoEnable:
                    HandleServoEnableMode(message, ip);
                    break;

                default:
                    AddCommadLog($"Unknown SDKAPIMode: {message.Mode}", ip);
                    break;
            }
        }

        /// <summary>Returns the currently selected device IP if available.</summary>
        private string GetDeviceIp()
        {
            return _selectedDevice?.Property?.Ip ?? string.Empty;
        }

        /// <summary>
        /// Merge incoming broadcast results into the current device list.
        /// </summary>
        private void HandleSearchMode(SDKMessage message)
        {
            if (message == null || message.DeviceInfos == null) return;

            App.Current.Dispatcher.Invoke(() =>
            {
                var incomingByIp = message.DeviceInfos
                    .Where(d => d != null && d.Property != null && d.Property.Ip != null)
                    .GroupBy(d => d.Property.Ip)
                    .Select(g => g.First())
                    .ToDictionary(d => d.Property.Ip);

                foreach (var kv in incomingByIp)
                {
                    string ip = kv.Key;
                    var incoming = kv.Value;

                    _currentScanIps.Add(ip); // accumulate during this scan cycle

                    var existing = SearchDeviceInfos.FirstOrDefault(d => d != null && d.Property != null && d.Property.Ip == ip);
                    int idx = DeviceManager.Instance.GetIndex(ip);
                    bool connected = (idx >= 0) && DeviceManager.Instance.GetStatus(idx);

                    if (existing == null)
                    {
                        if (incoming.Property == null) incoming.Property = new DeviceProperty();
                        incoming.IsConnected = connected;
                        SearchDeviceInfos.Add(incoming);
                    }
                    else
                    {
                        if (existing.Property == null) existing.Property = new DeviceProperty();
                        if (incoming.Property == null) incoming.Property = new DeviceProperty();

                        existing.Property.ModelName = incoming.Property.ModelName;
                        existing.Property.Port = incoming.Property.Port;
                        existing.Property.Mac = incoming.Property.Mac;
                        existing.Property.FirmwareVersion = incoming.Property.FirmwareVersion;
                        existing.Property.HwVersion = incoming.Property.HwVersion;
                        existing.Property.SubnetMask = incoming.Property.SubnetMask;
                        existing.Property.Gateway = incoming.Property.Gateway;
                        existing.Property.Ip = incoming.Property.Ip;
                        existing.IsConnected = connected;
                    }
                }

            });
        }

        /// <summary>
        /// Apply monitoring updates to the UI (dispatcher-safe).
        /// </summary>
        private void HandleMonitoringMode(SDKMessage message)
        {
            if (message == null || App.Current?.Dispatcher == null) return;

            // Guard against shutdown
            if (App.Current.Dispatcher.HasShutdownStarted || App.Current.Dispatcher.HasShutdownFinished) return;

            App.Current.Dispatcher.Invoke(() =>
            {
                MotionMonitor = message.DeviceConfiguration;
            });
        }

        /// <summary>
        /// Log SDK load info (or failure).
        /// </summary>
        private void HandleSDKLoad(SDKInfo info)
        {
            if (info.Status == SDKMessageStatus.LOAD)
            {
                LogSDKInfo(info);
            }
            else
            {
                AddCommadLog(string.Format("SDK Load : Fail"));
            }
        }

        /// <summary>
        /// Log servo enable results.
        /// </summary>
        private void HandleServoEnableMode(SDKMessage message, string ip)
        {
            string logMessage = message.Ret == 1
                ? $"Servo = {message.Ret}"
                : $"Servo fail = {message.Ret}";

            AddCommadLog(logMessage, ip);
        }

        #region Command methods

        /// <summary>
        /// Load/unload the CrossSDK DLL; updates UI and clears state on unload.
        /// </summary>
        private async void OnLoadSDK()
        {
            if (_sdkService == null) { AddCommadLog("SDK Service is null"); return; }

            // === LOAD ===
            if (!IsSDKLoad)
            {
                if (_isUnloading) { AddCommadLog("Currently unloading. Please wait."); return; }

                var info = _sdkService.LoadSDK();
                if (info == null || string.IsNullOrEmpty(info.Name))
                {
                    AddCommadLog("SDK Load : Fail");
                    return;
                }
                HandleSDKLoad(info);
                IsSDKLoad = true;
                RaiseCanExecutes();
                return;
            }

            // === UNLOAD ===
            if (_isUnloading) return;
            _isUnloading = true;
            RaiseCanExecutes();

            IsSDKLoad = false; // Immediately reflect disabled UI
            RaiseCanExecutes();

            // Stop timers/flags
            try { _searchTimer?.Stop(); } catch { }
            _isSearching = _searchStarted = false;

            // Proactively clear UI state (faster perceived response)
            try
            {
                if (SearchDeviceInfos != null)
                {
                    foreach (var d in SearchDeviceInfos) if (d != null) d.IsConnected = false;
                    SearchDeviceInfos.Clear();
                }
                MotionMonitor = new MotionMonitorInfo();
                MotionProfile = new MotionProfile();
                SaveLastGoodProfile();
                DeviceManager.Instance.Clear();
                SelectedDevice = null;
            }
            catch { }

            AddCommadLog("SDK Unload : Begin");

            // Await service unload to prevent races
            try
            {
                await (_sdkService as AcSDKService).UnLoadSDKAsync();
                AddCommadLog("SDK Unload : Done");
            }
            catch (Exception ex)
            {
                AddCommadLog($"SDK Unload : Exception - {ex.Message}");
            }
            finally
            {
                _isUnloading = false;
                RaiseCanExecutes();
            }
        }

        /// <summary>Clear position command.</summary>
        private void OnClearPosition()
        {
            if (SelectedDevice == null) return;
            var index = DeviceManager.Instance.GetIndex(SelectedDevice.Property.Ip);
            _sdkService.ClearPosition(index);
        }

        /// <summary>Absolute move command.</summary>
        private void OnAbsPosMove()
        {
            if (SelectedDevice == null) return;
            if (!ValidateAndWarn(MotionProfile)) return;
            var index = DeviceManager.Instance.GetIndex(SelectedDevice.Property.Ip);
            _sdkService.SetAbsMove(index, MotionProfile);
        }

        /// <summary>
        /// Log loaded SDK info.
        /// </summary>
        private void LogSDKInfo(SDKInfo info)
        {
            AddCommadLog("SDK Load    : Success");
            AddCommadLog($"Name        : {info.Name}");
            AddCommadLog($"Description : {info.Description}");
            AddCommadLog($"Company     : {info.Company}");
            AddCommadLog($"Build       : {info.BuildDate}");

            SDKInfo = info;
        }

        /// <summary>
        /// Connect button handler (sync path). Prefer <see cref="OnConnectAsync"/>.
        /// </summary>
        private void OnConnect()
        {
            if (!IsSDKLoad || _sdkService == null || SelectedDevice == null)
                return;

            if (!SelectedDevice.IsConnected)
            {
                DeviceConnection();
            }
            else
            {
                DeviceDisconnection();
            }
        }

        /// <summary>
        /// Synchronous device connect (legacy path).
        /// </summary>
        private void DeviceConnection()
        {
            if (!IsSDKLoad || _sdkService == null || SelectedDevice == null)
            {
                AddCommadLog("Cannot connect: SDK not loaded or device not selected.");
                return;
            }

            string ip = SelectedDevice.Property.Ip;

            // Assign/retrieve a stable index by IP
            int index = AssignNumber(ip);

            // Ensure device is registered at that index
            _sdkService.AddDevice(ip, SelectedDevice.Property.Port, index);

            int ret = _sdkService.Connect(index);

            if (ret > 0)
            {
                // Filter monitoring to this index for UI
                _sdkService.SetIndex(index, true);
            }

            ProcessConnectionResult(ret, ip, index);
        }

        /// <summary>
        /// Synchronous device disconnect (legacy path).
        /// </summary>
        private void DeviceDisconnection()
        {
            if (_sdkService == null || SelectedDevice == null) return;

            string ip = SelectedDevice.Property.Ip;
            int index = DeviceManager.Instance.GetIndex(ip);

            _sdkService.Disconnect(index);
            DeviceManager.Instance.UpdateConnectionStatus(index, false);
            UpdateDeviceConnectionStatus(ip, false);

            AddCommadLog("Disconnect", ip);

            RaiseCanExecutes();
        }

        /// <summary>
        /// Assigns a unique/stable index for the device IP (via <see cref="DeviceManager"/>).
        /// </summary>
        private int AssignNumber(string ip)
        {
            DeviceManager.Instance.AddDevice(ip);
            return DeviceManager.Instance.GetIndex(ip);
        }

        /// <summary>
        /// Handle connection outcome: logging and UI flags.
        /// </summary>
        private void ProcessConnectionResult(int ret, string ip, int index)
        {
            if (ret > 0)
            {
                AddCommadLog("Connect : Success", ip);
                DeviceManager.Instance.UpdateConnectionStatus(index, true);
                UpdateDeviceConnectionStatus(ip, true);
            }
            else
            {
                string errorMessage = Enum.IsDefined(typeof(ACError), ret)
                    ? $"Connect Fail : {ret}"
                    : "Connect Fail : Unknown";

                AddCommadLog(errorMessage, ip);

                DeviceManager.Instance.UpdateConnectionStatus(index, false);
                UpdateDeviceConnectionStatus(ip, false);
            }

            RaiseCanExecutes();
        }

        /// <summary>
        /// Update UI-bound connection flag for the specified IP.
        /// </summary>
        private void UpdateDeviceConnectionStatus(string ip, bool isConnected)
        {
            var device = SearchDeviceInfos.FirstOrDefault(p => p.Property.Ip == ip);
            if (device != null)
            {
                device.IsConnected = isConnected;
            }

            RaiseCanExecutes();
        }

        /// <summary>Emergency stop.</summary>
        private void OnEmergencyStop()
        {
            if (SelectedDevice == null) return;
            var index = DeviceManager.Instance.GetIndex(SelectedDevice.Property.Ip);
            _sdkService.EmergencyStop(index);
        }

        /// <summary>
        /// Broadcast search (opens progress dialog).
        /// </summary>
        public void OnSearch()
        {
            if (_sdkService == null || _isSearching || !IsSDKLoad) return;
            _isSearching = true;

            _currentScanIps.Clear();
            LastSelectedIp = SelectedDevice?.Property?.Ip;

            var vm = new ProgressBarViewModel();
            vm.Restart();
            var dlg = new ProgressBarView { Owner = Application.Current?.MainWindow, DataContext = vm };

            _sdkService.Search();
            AddCommadLog("Search");

            dlg.ShowDialog();
            _isSearching = false;
        }

        /// <summary>Set CW move.</summary>
        private void OnSetCW()
        {
            if (SelectedDevice == null) return;
            if (!ValidateAndWarn(MotionProfile)) return;
            var index = DeviceManager.Instance.GetIndex(SelectedDevice.Property.Ip);
            _sdkService.SetCW(index, MotionProfile);
        }

        /// <summary>Stop (slow).</summary>
        private void OnStopMovement()
        {
            if (SelectedDevice == null) return;
            var index = DeviceManager.Instance.GetIndex(SelectedDevice.Property.Ip);
            _sdkService.StopMovement(index);
        }

        /// <summary>CCW jog mouse up (stop).</summary>
        private void OnCCWJogMouseUp()
        {
            if (SelectedDevice == null) return;
            var index = DeviceManager.Instance.GetIndex(SelectedDevice.Property.Ip);
            _sdkService.StopCCWJog(index);
        }

        /// <summary>CCW jog mouse down (start).</summary>
        private void OnCCWJogMouseDown()
        {
            if (SelectedDevice == null) return;
            var index = DeviceManager.Instance.GetIndex(SelectedDevice.Property.Ip);
            _sdkService.StartCCWJog(index, MotionProfile);
        }

        /// <summary>CW jog mouse up (stop).</summary>
        private void OnCWJogMouseUp()
        {
            if (SelectedDevice == null) return;
            var index = DeviceManager.Instance.GetIndex(SelectedDevice.Property.Ip);
            _sdkService.StopCWJog(index);
        }

        /// <summary>CW jog mouse down (start).</summary>
        private void OnCWJogMouseDown()
        {
            if (SelectedDevice == null) return;
            var index = DeviceManager.Instance.GetIndex(SelectedDevice.Property.Ip);
            _sdkService.StartCWJog(index, MotionProfile);
        }

        /// <summary>Set CCW move.</summary>
        private void OnSetCCW()
        {
            if (SelectedDevice == null) return;
            if (!ValidateAndWarn(MotionProfile)) return;
            var index = DeviceManager.Instance.GetIndex(SelectedDevice.Property.Ip);
            _sdkService.SetCCW(index, MotionProfile);
        }

        /// <summary>
        /// Toggle servo state via SDK (uses current monitoring value to invert).
        /// </summary>
        private void OnSetServoEnable()
        {
            if (SelectedDevice == null) return;

            if (_sdkService != null)
            {
                int index = DeviceManager.Instance.GetIndex(SelectedDevice.Property.Ip);
                if (DeviceManager.Instance.GetStatus(index) == true)
                {
                    _sdkService.SetServoEnable(index, !_motionMonitor.ServoEnable);
                }
            }
        }

        #endregion

        /// <summary>
        /// Update service filter for currently selected device (which axis data to forward).
        /// </summary>
        private void ChangedSeletecItem()
        {
            if (_sdkService != null && SelectedDevice != null)
            {
                int index = DeviceManager.Instance.GetIndex(SelectedDevice.Property.Ip);
                bool IsConnect = DeviceManager.Instance.GetStatus(index);

                if (index > -1)
                    _sdkService.SetIndex(index, DeviceManager.Instance.GetStatus(index));
            }
        }

        /// <summary>
        /// Append a formatted log entry with optional IP prefix.
        /// </summary>
        private void AddCommadLog(string aData, string ip = null)
        {
            if (!string.IsNullOrEmpty(aData))
            {
                App.Current.Dispatcher.Invoke(() =>
                {
                    string logEntry = string.IsNullOrEmpty(ip)
                        ? $"[{DateTime.Now}] : {aData}"
                        : $"[{DateTime.Now}] {ip} : {aData}";

                    CommandLogs.Add(logEntry);
                });
            }
        }

        /// <summary>True if any device in the list is connected.</summary>
        private bool IsAnyDeviceConnected()
        {
            return SearchDeviceInfos != null
                && SearchDeviceInfos.Any(d => d != null && d.IsConnected);
        }

        /// <summary>True if a device is selected and connected according to DeviceManager.</summary>
        private bool IsDeviceSelectedAndConnected()
        {
            if (SelectedDevice == null || SelectedDevice.Property == null) return false;
            var idx = DeviceManager.Instance.GetIndex(SelectedDevice.Property.Ip);
            return idx >= 0 && DeviceManager.Instance.GetStatus(idx);
        }

        private bool CanUseSdk() => IsSDKLoad && !_isUnloading;
        private bool CanRunMotion() => IsSDKLoad && !_isUnloading && IsDeviceSelectedAndConnected();
    }
}
