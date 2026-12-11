using System.Globalization;
using System.Windows.Controls;

namespace ACSMotion.Sample.Behaviors
{
    /// <summary>
    /// ValidationRule for integer input with optional semantics:
    /// - Disallows empty input
    /// - Requires a valid integer format
    /// - Enforces 32-bit signed integer range
    /// - If used for Speed/Time fields: must be positive (> 0)
    /// - If used for Position fields: optionally disallow negatives
    /// </summary>
    public class Int32RangeValidationRule : ValidationRule
    {
        /// <summary>
        /// When true, treats the value as a "Speed" and requires it to be positive (> 0).
        /// </summary>
        public bool IsSpeedField { get; set; }

        /// <summary>
        /// When true, treats the value as "Time" and requires it to be positive (> 0).
        /// </summary>
        public bool IsTimeField { get; set; }

        /// <summary>
        /// For "Position" usage (when both IsSpeedField and IsTimeField are false):
        /// if false, negative values are not allowed.
        /// </summary>
        public bool AllowNegativePosition { get; set; }

        /// <summary>
        /// Core validation logic.
        /// </summary>
        /// <param name="value">The bound value (typically TextBox.Text).</param>
        /// <param name="cultureInfo">Culture info (not used here).</param>
        /// <returns>ValidationResult.ValidResult if valid; otherwise an error with a message.</returns>
        public override ValidationResult Validate(object value, CultureInfo cultureInfo)
        {
            // Normalize text (null-safe, trim whitespace)
            string text = (value ?? "").ToString().Trim();

            // 1) Required
            if (string.IsNullOrWhiteSpace(text))
                return new ValidationResult(false, "Value is required.");

            // 2) Integer format (use long first to detect out-of-range before casting to int)
            if (!long.TryParse(text, out long v))
                return new ValidationResult(false, "Enter a valid integer number.");

            // 3) Must fit in 32-bit signed integer range
            if (v < int.MinValue || v > int.MaxValue)
                return new ValidationResult(false, "Value must be within 32-bit integer range.");

            // Safe to cast
            int num = (int)v;

            // 4) Field-specific rules
            if (IsSpeedField && num <= 0)
                return new ValidationResult(false, "Speed must be a positive number.");

            if (IsTimeField && num <= 0)
                return new ValidationResult(false, "Time must be a positive number.");

            // If neither speed nor time, treat as position
            if (!IsSpeedField && !IsTimeField)
            {
                if (!AllowNegativePosition && num < 0)
                    return new ValidationResult(false, "Position cannot be negative.");
            }

            // 5) All checks passed
            return ValidationResult.ValidResult;
        }
    }
}
