using ACSMotion.Sample.Enums;
using System.ComponentModel;
using System.Runtime.CompilerServices;

namespace ACSMotion.Sample.Model
{
    /// <summary>
    /// View-model for monitoring motion controller state.
    /// Implements INotifyPropertyChanged for data binding (e.g., WPF).
    /// </summary>
    public class MotionMonitorInfo : INotifyPropertyChanged
    {
        // NOTE: All public properties use SetProperty to raise PropertyChanged only when the value changes.

        private string _ipAddress;
        /// <summary>Controller IP address.</summary>
        public string IpAddress
        {
            get => _ipAddress;
            set => SetProperty(ref _ipAddress, value);
        }

        private int _port;
        /// <summary>Controller TCP/UDP port.</summary>
        public int Port
        {
            get => _port;
            set => SetProperty(ref _port, value);
        }

        // TODO: This field is private and unused externally.
        // Consider exposing it as a property (e.g., MacAddress) if you need it in the UI/binding.
        private string _MacAddress;

        private bool _servoEnable;
        /// <summary>True if the servo is enabled (drive powered/ready).</summary>
        public bool ServoEnable
        {
            get => _servoEnable;
            set => SetProperty(ref _servoEnable, value);
        }

        private bool _inPosition;
        /// <summary>True if the axis reports "in position".</summary>
        public bool InPosition
        {
            get => _inPosition;
            set => SetProperty(ref _inPosition, value);
        }

        private int _posLogic;
        /// <summary>Commanded/logic position (controller units).</summary>
        public int PosLogic
        {
            get => _posLogic;
            set => SetProperty(ref _posLogic, value);
        }

        private int _posReal;
        /// <summary>Actual/feedback position (controller units).</summary>
        public int PosReal
        {
            get => _posReal;
            set => SetProperty(ref _posReal, value);
        }

        private int _logicSpeed;
        /// <summary>Commanded speed (logic/planned).</summary>
        public int LogicSpeed
        {
            get => _logicSpeed;
            set => SetProperty(ref _logicSpeed, value);
        }

        private int _realSpeed;
        /// <summary>Measured/actual speed.</summary>
        public int RealSpeed
        {
            get => _realSpeed;
            set => SetProperty(ref _realSpeed, value);
        }

        private int _logicRotation;
        /// <summary>Commanded rotation (logic/planned).</summary>
        public int LogicRotation
        {
            get => _logicRotation;
            set => SetProperty(ref _logicRotation, value);
        }

        private int _realRotation;
        /// <summary>Measured/actual rotation.</summary>
        public int RealRotation
        {
            get => _realRotation;
            set => SetProperty(ref _realRotation, value);
        }

        private int _programStep;
        /// <summary>Current program step number (if a motion program is running).</summary>
        public int ProgramStep
        {
            get => _programStep;
            set => SetProperty(ref _programStep, value);
        }

        private int _temperature;
        /// <summary>Device/drive temperature (units depend on controller; typically °C).</summary>
        public int Temperature
        {
            get => _temperature;
            set => SetProperty(ref _temperature, value);
        }

        private int _loadFactor;
        /// <summary>Load factor / torque utilization (0–100% typical).</summary>
        public int LoadFactor
        {
            get => _loadFactor;
            set => SetProperty(ref _loadFactor, value);
        }

        private int _highState;
        /// <summary>High threshold/state value (domain-specific usage).</summary>
        public int HighState
        {
            get => _highState;
            set => SetProperty(ref _highState, value);
        }

        private int _lowState;
        /// <summary>Low threshold/state value (domain-specific usage).</summary>
        public int LowState
        {
            get => _lowState;
            set => SetProperty(ref _lowState, value);
        }

        private RunningMode _runningMode;
        /// <summary>Current controller running mode.</summary>
        public RunningMode RunningMode
        {
            get => _runningMode;
            set => SetProperty(ref _runningMode, value);
        }

        // Digital/IO status aggregates
        private DigitalPinStatus _digitalPinStatus = new DigitalPinStatus();
        /// <summary>Snapshot of digital pin states and IO.</summary>
        public DigitalPinStatus DigitalPinStatus
        {
            get => _digitalPinStatus;
            set => SetProperty(ref _digitalPinStatus, value);
        }

        private AlramStatus _alramStatus = new AlramStatus();
        /// <summary>Alarm/Warning status of the controller.</summary>
        /// <remarks>
        /// NOTE: Class and property names contain typos ("Alram", "Warring").
        /// Consider renaming to <c>AlarmStatus</c> and <c>Warning</c> in a future breaking-change release.
        /// </remarks>
        public AlramStatus AlramStatus
        {
            get => _alramStatus;
            set => SetProperty(ref _alramStatus, value);
        }

        /// <summary>
        /// Initializes defaults to safe/zeroed values suitable for UI binding.
        /// </summary>
        public MotionMonitorInfo()
        {
            PosLogic = 0;
            PosReal = 0;
            ServoEnable = false;
            InPosition = false;

            // Re-create to ensure fresh instances for bindings.
            AlramStatus = new AlramStatus();
            DigitalPinStatus = new DigitalPinStatus();
        }

        /// <inheritdoc />
        public event PropertyChangedEventHandler PropertyChanged;

        /// <summary>
        /// Raises the PropertyChanged event for a given property.
        /// </summary>
        protected void OnPropertyChanged([CallerMemberName] string propertyName = null)
        {
            PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(propertyName));
        }

        /// <summary>
        /// Helper to set a backing field and raise PropertyChanged only when the value actually changes.
        /// </summary>
        protected bool SetProperty<T>(ref T field, T value, [CallerMemberName] string propertyName = null)
        {
            if (Equals(field, value)) return false;
            field = value;
            OnPropertyChanged(propertyName);
            return true;
        }
    }

    /// <summary>
    /// Digital IO status for the controller (bitfields or numeric states).
    /// </summary>
    public class DigitalPinStatus : INotifyPropertyChanged
    {
        private long _pin;
        /// <summary>Bitfield representing pin configuration or state.</summary>
        public long Pin
        {
            get => _pin;
            set => SetProperty(ref _pin, value);
        }

        private long _pOut;
        /// <summary>Processed/primary output bitfield (naming depends on controller docs).</summary>
        public long POut
        {
            get => _pOut;
            set => SetProperty(ref _pOut, value);
        }

        private long _digitalInput;
        /// <summary>Digital input bitfield (bank 1).</summary>
        public long DigitalInput
        {
            get => _digitalInput;
            set => SetProperty(ref _digitalInput, value);
        }

        private long _digitalInput2;
        /// <summary>Digital input bitfield (bank 2).</summary>
        public long DigitalInput2
        {
            get => _digitalInput2;
            set => SetProperty(ref _digitalInput2, value);
        }

        private long _digitalInput3;
        /// <summary>Digital input bitfield (bank 3).</summary>
        public long DigitalInput3
        {
            get => _digitalInput3;
            set => SetProperty(ref _digitalInput3, value);
        }

        private long _remoteOutPut;
        /// <summary>Remote output bitfield.</summary>
        /// <remarks>
        /// NOTE: Property name uses <c>OutPut</c> instead of <c>Output</c>.
        /// Consider renaming to <c>RemoteOutput</c> in a future breaking-change release.
        /// </remarks>
        public long RemoteOutPut
        {
            get => _remoteOutPut;
            set => SetProperty(ref _remoteOutPut, value);
        }

        /// <summary>
        /// Initialize all digital fields to 0.
        /// </summary>
        public DigitalPinStatus()
        {
            Pin = 0;
            DigitalInput = 0;
            DigitalInput2 = 0;
            DigitalInput3 = 0;
            RemoteOutPut = 0;
        }

        /// <inheritdoc />
        public event PropertyChangedEventHandler PropertyChanged;

        /// <summary>Raise PropertyChanged for a given property.</summary>
        protected void OnPropertyChanged([CallerMemberName] string propertyName = null)
        {
            PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(propertyName));
        }

        /// <summary>Set a backing field and raise PropertyChanged if the value changed.</summary>
        protected bool SetProperty<T>(ref T field, T value, [CallerMemberName] string propertyName = null)
        {
            if (Equals(field, value)) return false;
            field = value;
            OnPropertyChanged(propertyName);
            return true;
        }
    }

    /// <summary>
    /// Alarm and warning status for the controller.
    /// </summary>
    public class AlramStatus : INotifyPropertyChanged
    {
        private long _alram;
        /// <summary>Alarm flags bitfield.</summary>
        /// <remarks>
        /// NOTE: Property name contains a typo. Consider renaming to <c>Alarm</c>.
        /// </remarks>
        public long Alram
        {
            get => _alram;
            set => SetProperty(ref _alram, value);
        }

        private long _warring;
        /// <summary>Warning flags bitfield.</summary>
        /// <remarks>
        /// NOTE: Property name contains a typo. Consider renaming to <c>Warning</c>.
        /// </remarks>
        public long Warring
        {
            get => _warring;
            set => SetProperty(ref _warring, value);
        }

        /// <inheritdoc />
        public event PropertyChangedEventHandler PropertyChanged;

        /// <summary>Raise PropertyChanged for a given property.</summary>
        protected void OnPropertyChanged([CallerMemberName] string propertyName = null)
        {
            PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(propertyName));
        }

        /// <summary>Set a backing field and raise PropertyChanged if the value changed.</summary>
        protected bool SetProperty<T>(ref T field, T value, [CallerMemberName] string propertyName = null)
        {
            if (Equals(field, value)) return false;
            field = value;
            OnPropertyChanged(propertyName);
            return true;
        }
    }
}
