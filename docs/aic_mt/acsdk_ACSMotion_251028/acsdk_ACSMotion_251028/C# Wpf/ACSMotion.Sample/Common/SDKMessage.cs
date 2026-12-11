using ACSMotion.Sample.Enums;
using ACSMotion.Sample.Model;
using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Threading.Tasks;

namespace ACSMotion.Sample.Common
{
    /// <summary>
    /// Status values used to represent the load state of an SDK.
    /// </summary>
    public enum SDKMessageStatus
    {
        NONE,  // No status / not set
        LOAD,  // Successfully loaded
        FAIL,  // Failed to load
    }

    /// <summary>
    /// Basic information about an SDK (metadata + versioning).
    /// </summary>
    public class SDKInfo
    {
        /// <summary>Human-readable SDK name.</summary>
        public string Name { get; set; }

        /// <summary>Short description of the SDK.</summary>
        public string Description { get; set; }

        /// <summary>Company/vendor name.</summary>
        public string Company { get; set; }

        /// <summary>Category or product family.</summary>
        public string Category { get; set; }

        /// <summary>Build date string (format defined by the producer).</summary>
        public string BuildDate { get; set; }

        /// <summary>Major version component.</summary>
        public int Major { get; set; }

        /// <summary>Minor version component.</summary>
        public int Minor { get; set; }

        /// <summary>Build number component.</summary>
        public int Build { get; set; }

        /// <summary>Patch version component.</summary>
        public int Patch { get; set; }

        /// <summary>
        /// Composed version string. Not automatically updated in the parameterless
        /// constructor—call GetVersion() after setting components if needed.
        /// </summary>
        public string Version { get; set; }

        /// <summary>Current load status of this SDK.</summary>
        public SDKMessageStatus Status { get; set; }

        /// <summary>
        /// Default constructor initializes with "No Device" and FAIL status.
        /// Version is not composed here; call GetVersion() if you set version parts later.
        /// </summary>
        public SDKInfo()
        {
            Name = "No Device";
            Description = string.Empty;
            Company = string.Empty;
            Category = string.Empty;
            BuildDate = string.Empty;
            Major = 0;
            Minor = 0;
            Build = 0;
            Patch = 0;
            Status = SDKMessageStatus.FAIL;
        }

        /// <summary>
        /// Constructor that sets all fields and composes the Version string.
        /// </summary>
        public SDKInfo(string name, string description, string company,
                    string category, string buildDate, int major,
                    int minor, int build, int patch, SDKMessageStatus status)
        {
            Name = name;
            Description = description;
            Company = company;
            Category = category;
            BuildDate = buildDate;
            Major = major;
            Minor = minor;
            Build = build;
            Patch = patch;
            Status = status;

            Version = GetVersion();
        }

        /// <summary>
        /// Compose the version string in the format "Major.Minor.Patch.Build".
        /// </summary>
        public string GetVersion()
        {
            return $"{Major}.{Minor}.{Patch}.{Build}";
        }
    }

    /// <summary>
    /// Message container passed around the SDK layer:
    /// - Mode: which API/mode is being used
    /// - DeviceInfos: discovered/selected devices
    /// - DeviceConfiguration: configuration snapshot
    /// - Index/Ret: optional indexing and return code
    /// - Description: optional human-readable detail
    /// </summary>
    public class SDKMessage
    {
        /// <summary>API mode (see SDKAPIMode enum).</summary>
        public SDKAPIMode Mode { get; set; }

        /// <summary>Collection of device descriptors relevant to this message.</summary>
        public List<DeviceInfo> DeviceInfos { get; set; }

        /// <summary>Configuration associated with the devices/operation.</summary>
        public MotionMonitorInfo DeviceConfiguration { get; set; }

        /// <summary>Optional message index or correlation identifier.</summary>
        public int Index { get; set; }

        /// <summary>Return/result code from an operation (0 = success by convention here).</summary>
        public int Ret { get; set; }

        /// <summary>Optional human-readable description or error text.</summary>
        public string Description { get; set; } = string.Empty;

        /// <summary>
        /// Construct a message with a given API mode.
        /// Initializes Ret=0, empty DeviceInfos, and a new DeviceConfiguration.
        /// </summary>
        public SDKMessage(SDKAPIMode mode)
        {
            Ret = 0;
            DeviceInfos = new List<DeviceInfo>();
            this.Mode = mode; 
            DeviceConfiguration = new MotionMonitorInfo();
        }

        /// <summary>
        /// Construct a message with index, return code, and API mode.
        /// Initializes an empty DeviceInfos and a new DeviceConfiguration.
        /// </summary>
        public SDKMessage(int index, int ret, SDKAPIMode mode)
        {
            Ret = ret;
            Index = index;
            DeviceInfos = new List<DeviceInfo>();
            this.Mode = mode;
            DeviceConfiguration = new MotionMonitorInfo();
        }

        /// <summary>
        /// Construct a message with index, return code, API mode, and description.
        /// Initializes an empty DeviceInfos and a new DeviceConfiguration.
        /// </summary>
        public SDKMessage(int index, int ret, SDKAPIMode mode, string desc)
        {
            Description = desc;
            Ret = ret;
            Index = index;
            DeviceInfos = new List<DeviceInfo>();
            this.Mode = mode;
            DeviceConfiguration = new MotionMonitorInfo();
        }
    }
}
