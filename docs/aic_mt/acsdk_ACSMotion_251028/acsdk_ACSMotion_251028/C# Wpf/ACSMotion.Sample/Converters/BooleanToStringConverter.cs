using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Text;
using System.Threading.Tasks;
using System.Windows.Data;

namespace ACSMotion.Sample.Converters
{
    /// <summary>
    /// Converts a boolean connection state to a button label:
    ///   true  -> "Disconnect"
    ///   false -> "Connect"
    /// Any non-boolean input returns "Unknown".
    /// </summary>
    public class BooleanToStringConverter : IValueConverter
    {
        /// <summary>
        /// Convert from bool to a display string.
        /// </summary>
        /// <param name="value">Expected to be a bool (connected state).</param>
        /// <param name="targetType">Ignored.</param>
        /// <param name="parameter">Ignored.</param>
        /// <param name="culture">Ignored.</param>
        public object Convert(object value, Type targetType, object parameter, CultureInfo culture)
        {
            if (value is bool isConnected)
            {
                return isConnected ? "Disconnect" : "Connect";
            }
            return "Unknown";
        }

        /// <summary>
        /// Not implemented: this converter is intended for one-way binding only.
        /// </summary>
        public object ConvertBack(object value, Type targetType, object parameter, CultureInfo culture)
        {
            throw new NotImplementedException(); // No two-way conversion required
        }
    }

    /// <summary>
    /// Converts a boolean SDK load state to a button label:
    ///   true  -> "SDK UnLoad"
    ///   false -> "SDK Load"
    /// Any non-boolean input returns "Unknown".
    /// </summary>
    public class BooleanToStringLoadConverter : IValueConverter
    {
        /// <summary>
        /// Convert from bool to a display string for SDK load/unload.
        /// </summary>
        /// <param name="value">Expected to be a bool (SDK loaded state).</param>
        /// <param name="targetType">Ignored.</param>
        /// <param name="parameter">Ignored.</param>
        /// <param name="culture">Ignored.</param>
        public object Convert(object value, Type targetType, object parameter, CultureInfo culture)
        {
            if (value is bool isSDKLoad)
            {
                return isSDKLoad ? "SDK UnLoad" : "SDK Load";
            }
            return "Unknown";
        }

        /// <summary>
        /// Not implemented: this converter is intended for one-way binding only.
        /// </summary>
        public object ConvertBack(object value, Type targetType, object parameter, CultureInfo culture)
        {
            throw new NotImplementedException(); // No two-way conversion required
        }
    }
}
