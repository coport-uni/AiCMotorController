using System;
using System.ComponentModel;
using System.Globalization;
using System.Linq;
using System.Windows.Data;

namespace ACSMotion.Sample.Converters
{
    /// <summary>
    /// Converts enum values to their [Description] text (if present) and back.
    /// Forward (Convert): Enum -> string (Description or enum name)
    /// Backward (ConvertBack): string (Description or name) -> Enum value
    ///
    /// Notes:
    /// - Convert assumes 'value' is a non-null Enum.
    /// - ConvertBack searches all values of the target enum type by comparing
    ///   their DescriptionAttribute (or name when no description) with the input string.
    /// </summary>
    public class EnumDescriptionConverter : IValueConverter
    {
        /// <summary>
        /// Enum -> string. Returns DescriptionAttribute if present; otherwise the enum name.
        /// </summary>
        public object Convert(object value, Type targetType, object parameter, CultureInfo culture)
        {
            return EnumHelper.GetDescription((Enum)value);
        }

        /// <summary>
        /// string -> Enum. Matches by DescriptionAttribute first (or by name if no description).
        /// Returns null if no matching enum value is found.
        /// </summary>
        public object ConvertBack(object value, Type targetType, object parameter, CultureInfo culture)
        {
            foreach (Enum enumValue in Enum.GetValues(targetType))
            {
                if (EnumHelper.GetDescription(enumValue) == value.ToString())
                    return enumValue;
            }
            return null;
        }
    }

    /// <summary>
    /// Helper methods for working with enums that use DescriptionAttribute.
    /// </summary>
    public static class EnumHelper
    {
        /// <summary>
        /// Returns the DescriptionAttribute text for an enum value, if available;
        /// otherwise returns the enum's name (e.g., "MyValue").
        /// </summary>
        public static string GetDescription(Enum value)
        {
            var fieldInfo = value.GetType().GetField(value.ToString());
            var attributes = (DescriptionAttribute[])fieldInfo.GetCustomAttributes(typeof(DescriptionAttribute), false);

            return attributes?.FirstOrDefault()?.Description ?? value.ToString();
        }
    }
}
