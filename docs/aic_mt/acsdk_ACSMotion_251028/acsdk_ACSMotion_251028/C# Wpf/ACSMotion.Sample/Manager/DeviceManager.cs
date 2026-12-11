using ACSMotion.Sample.Model;
using System;
using System.Collections.Generic;
using System.Diagnostics.Eventing.Reader;
using System.Linq;
using System.Text;
using System.Threading.Tasks;
using System.Windows.Input;

namespace ACSMotion.Sample.Manager
{
    /// <summary>
    /// Holds status information for a single device.
    /// </summary>
    public class DeviceStatus
    {
        /// <summary>IP address of the device.</summary>
        public string IpAddress { get; set; }

        /// <summary>Indicates whether the device is currently connected.</summary>
        public bool IsConnected { get; set; }

        public DeviceStatus(string ipAddress, bool isConnected)
        {
            IpAddress = ipAddress;
            IsConnected = isConnected;
        }
    }

    /// <summary>
    /// Manages devices by mapping an integer index to device status information.
    /// Implements a simple lazy-initialized singleton (not thread-safe).
    /// </summary>
    public sealed class DeviceManager
    {
        private static DeviceManager _instance;

        // Pool of reusable indices for devices that were removed (if/when removal is implemented).
        private List<int> availableNumbers;

        // Stores the most recently added index for quick retrieval.
        private int _lastAddedIndex = 0;

        // Core mapping: device index -> device status.
        private readonly Dictionary<int, DeviceStatus> _deviceIndexMap = new Dictionary<int, DeviceStatus>();

        public DeviceManager()
        {
            availableNumbers = new List<int>();
        }

        /// <summary>
        /// Singleton instance accessor (lazy init; NOT thread-safe).
        /// </summary>
        /// <remarks>
        /// TODO: If accessed from multiple threads, protect with locking or use a thread-safe pattern.
        /// </remarks>
        public static DeviceManager Instance
        {
            get
            {
                if (_instance == null)
                {
                    _instance = new DeviceManager();
                }
                return _instance;
            }
        }

        /// <summary>
        /// Gets the index of a device by its IP address.
        /// </summary>
        /// <param name="ip">IP address to search for.</param>
        /// <returns>
        /// The device index if found; otherwise -1.
        /// </returns>
        public int GetIndex(string ip)
        {
            // Find the first key (index) where the IP matches.
            var match = _deviceIndexMap.Where(x => x.Value.IpAddress == ip).Select(x => x.Key).FirstOrDefault();

            // Return -1 when no match is found.
            return _deviceIndexMap.Any(x => x.Value.IpAddress == ip) ? match : -1;
        }

        /// <summary>
        /// Gets the IP address associated with a given device index.
        /// </summary>
        /// <param name="index">Device index.</param>
        /// <returns>IP address.</returns>
        /// <exception cref="InvalidOperationException">Thrown if the index is not found.</exception>
        /// <remarks>
        /// TODO: Consider TryGet pattern to avoid exceptions on missing keys.
        /// </remarks>
        public string GetIpAddress(int index)
        {
            // First(...) will throw if the index does not exist.
            return _deviceIndexMap.First(x => x.Key == index).Value.IpAddress;
        }

        /// <summary>
        /// Returns the connection status of the device by index.
        /// </summary>
        /// <param name="index">Device index.</param>
        /// <returns>
        /// True if connected; false if not connected or if the index is invalid.
        /// </returns>
        public bool GetStatus(int index)
        {
            // If map is empty or the index doesn't exist, return false.
            if (_deviceIndexMap.Count == 0 || !_deviceIndexMap.ContainsKey(index))
            {
                return false;
            }

            return _deviceIndexMap[index].IsConnected;
        }

        /// <summary>
        /// Adds a device with the given IP and assigns an index automatically.
        /// Reuses an available index from the pool if possible.
        /// </summary>
        /// <param name="ip">Device IP address.</param>
        public void AddDevice(string ip)
        {
            int index = 0;

            if (availableNumbers.Count > 0)
            {
                // Reuse a previously freed index if available.
                index = availableNumbers[0];
                availableNumbers.RemoveAt(0);
            }
            else
            {
                // Otherwise assign the next index (current count).
                index = _deviceIndexMap.Count;
            }

            _lastAddedIndex = index;

            // New devices start as disconnected by default.
            _deviceIndexMap.Add(index, new DeviceStatus(ip, false));
        }

        /// <summary>
        /// Adds a device with the given IP at a specific index.
        /// </summary>
        /// <param name="ip">Device IP address.</param>
        /// <param name="index">Target device index.</param>
        /// <remarks>
        /// TODO: Validate that the index is not already used. Consider returning a bool for success/failure.
        /// </remarks>
        public void AddDevice(string ip, int index)
        {
            _deviceIndexMap.Add(index, new DeviceStatus(ip, false));
        }

        /// <summary>
        /// Clears all devices and resets internal state.
        /// </summary>
        public void Clear()
        {
            _deviceIndexMap.Clear();
            _lastAddedIndex = 0;
            availableNumbers.Clear();
        }

        /// <summary>
        /// Gets the most recently added device index, if it still exists.
        /// </summary>
        /// <returns>
        /// The last added index if available; otherwise 0.
        /// </returns>
        /// <remarks>
        /// NOTE: Returns 0 when no devices exist. If 0 can be a valid result,
        /// consider returning nullable int (int?) to disambiguate.
        /// </remarks>
        public int GetLastAddedNumber()
        {
            if (_deviceIndexMap.Count > 0)
            {
                if (_deviceIndexMap.ContainsKey(_lastAddedIndex))
                {
                    return _lastAddedIndex;
                }
                else
                {
                    // If the stored last index was removed, fall back to the last key in the map.
                    var lastindex = _deviceIndexMap.LastOrDefault();
                    _lastAddedIndex = lastindex.Key;
                    return _lastAddedIndex;
                }
            }
            return 0;
        }

        /// <summary>
        /// Updates the connection status for a device at the specified index.
        /// </summary>
        /// <param name="index">Device index.</param>
        /// <param name="isConnected">New connection status.</param>
        public void UpdateConnectionStatus(int index, bool isConnected)
        {
            if (_deviceIndexMap.ContainsKey(index))
            {
                _deviceIndexMap[index].IsConnected = isConnected;
            }
            else
            {
                // Log to console when index is missing.
                Console.WriteLine($"Index {index} not found in the device map.");
            }
        }

        /// <summary>
        /// Gets the current number of devices managed by this instance.
        /// </summary>
        /// <returns>Count of devices.</returns>
        /// <remarks>
        /// TODO: Consider renaming to <c>GetDeviceCount</c> for clarity. (Current name has a typo.)
        /// </remarks>
        public int GetListLastdNumber()
        {
            return _deviceIndexMap.Count();
        }

        // ------------------------------------------------------------------------------------
        // Suggested future additions:
        // - public bool TryGetIpAddress(int index, out string ip)
        // - public bool TryGetIndex(string ip, out int index)
        // - public bool RemoveDevice(int index): remove from map and push index into availableNumbers
        // - Thread-safety: wrap all public methods that mutate/read shared state with locks,
        //   or switch to a ConcurrentDictionary and concurrent-safe collections.
        // - Validation: prevent duplicate IPs or provide a policy for handling them.
        // ------------------------------------------------------------------------------------
    }
}
