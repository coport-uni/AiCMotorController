using System.ComponentModel;

namespace ACSMotion.Sample.Model
{
    /// <summary>
    /// View-model representing a single device and its connection state.
    /// Implements <see cref="INotifyPropertyChanged"/> for UI data binding.
    /// </summary>
    public class DeviceInfo : INotifyPropertyChanged
    {
        private bool _isConnected;

        /// <summary>
        /// Indicates whether the device is currently connected.
        /// Raises <see cref="PropertyChanged"/> when updated.
        /// </summary>
        public bool IsConnected
        {
            get => _isConnected;
            set
            {
                if (_isConnected != value)
                {
                    _isConnected = value;
                    OnPropertyChanged(nameof(IsConnected));
                }
            }
        }

        /// <summary>
        /// Optional message describing the latest status or error.
        /// </summary>
        /// <remarks>
        /// NOTE: This is a public field (not a property), so changing it will NOT trigger
        /// <see cref="PropertyChanged"/>. Consider converting to an auto-property if you
        /// need UI updates when it changes.
        /// </remarks>
        public string Message;

        /// <summary>
        /// Optional human-readable description of the device.
        /// </summary>
        public string Description { get; set; }

        /// <summary>
        /// Static properties and network info reported by the device.
        /// </summary>
        /// <remarks>
        /// Changing members inside <see cref="DeviceProperty"/> will not automatically
        /// raise <see cref="PropertyChanged"/> on <see cref="DeviceInfo"/>. If you need
        /// UI updates for nested changes, raise events manually or implement nested
        /// notifications.
        /// </remarks>
        public DeviceProperty Property { get; set; }

        /// <summary>
        /// Initializes a new <see cref="DeviceInfo"/> with defaults.
        /// </summary>
        public DeviceInfo()
        {
            Property = new DeviceProperty();
            IsConnected = false;
        }

        /// <inheritdoc />
        public event PropertyChangedEventHandler PropertyChanged;

        /// <summary>
        /// Raises the <see cref="PropertyChanged"/> event for the specified property.
        /// </summary>
        protected void OnPropertyChanged(string propertyName)
        {
            PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(propertyName));
        }
    }

    /// <summary>
    /// Collection of device-reported properties such as firmware and network info.
    /// </summary>
    public class DeviceProperty
    {
        /// <summary>
        /// The local network adapter configuration used to reach the device.
        /// </summary>
        public Adapter Adapter { get; set; } = new Adapter();

        /// <summary>
        /// Broadcast protocol version (device discovery), if applicable.
        /// </summary>
        public int BroadcastVersion { get; set; }

        /// <summary>
        /// FPGA version string (e.g., "v1.2.3").
        /// </summary>
        public string FpgaVersion { get; set; }

        /// <summary>
        /// Firmware version string (e.g., "2.5.0").
        /// </summary>
        public string FirmwareVersion { get; set; }

        /// <summary>
        /// Device gateway address (IPv4/IPv6 string).
        /// </summary>
        public string Gateway { get; set; }

        /// <summary>
        /// Hardware revision identifier.
        /// </summary>
        public string HwVersion { get; set; }

        /// <summary>
        /// Indicates in-use status; meaning is device/protocol-specific.
        /// </summary>
        public int InUse { get; set; }

        /// <summary>
        /// Device IP address (IPv4/IPv6 string).
        /// </summary>
        public string Ip { get; set; }

        /// <summary>
        /// Device MAC address (e.g., "00:11:22:33:44:55").
        /// </summary>
        public string Mac { get; set; }

        /// <summary>
        /// Device model name (SKU or product line).
        /// </summary>
        public string ModelName { get; set; }

        /// <summary>
        /// Device network port (e.g., TCP/UDP).
        /// </summary>
        public int Port { get; set; }

        /// <summary>
        /// Device subnet mask (IPv4 string).
        /// </summary>
        public string SubnetMask { get; set; }

        /// <summary>
        /// Initializes a new <see cref="DeviceProperty"/>.
        /// </summary>
        public DeviceProperty()
        {
        }
    }

    /// <summary>
    /// Local network adapter settings used to communicate with the device.
    /// </summary>
    public class Adapter
    {
        /// <summary>
        /// DHCP enabled flag (commonly 0 or 1 from device APIs).
        /// </summary>
        /// <remarks>
        /// NOTE: Consider exposing as <c>bool</c> in higher-level code for convenience,
        /// while preserving the integer mapping for low-level protocol compatibility.
        /// </remarks>
        public int DhcpEnabled { get; set; }

        /// <summary>
        /// Gateway address for the adapter (IPv4/IPv6 string).
        /// </summary>
        public string Gateway { get; set; }

        /// <summary>
        /// IP address assigned to the adapter (IPv4/IPv6 string).
        /// </summary>
        public string Ip { get; set; }

        /// <summary>
        /// Subnet mask for the adapter (IPv4 string).
        /// </summary>
        public string SubnetMask { get; set; }
    }
}
