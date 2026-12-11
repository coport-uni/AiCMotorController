using ACSMotion.Sample.Enums;

namespace ACSMotion.Sample.Model
{
    /// <summary>
    /// Motion profile parameters for a move command or homing routine.
    /// </summary>
    public class MotionProfile
    {
        /// <summary>
        /// Maximum target speed (units depend on controller configuration, e.g., mm/s or deg/s).
        /// </summary>
        public int MaxSpeed { get; set; } = 40;

        /// <summary>
        /// Starting speed (often the initial speed before acceleration).
        /// </summary>
        public int StartSpeed { get; set; } = 10;

        /// <summary>
        /// Deceleration time (controller-specific units, e.g., milliseconds or ticks).
        /// </summary>
        public int DecelTime { get; set; } = 10;

        /// <summary>
        /// Acceleration time (controller-specific units, e.g., milliseconds or ticks).
        /// </summary>
        public int AccelTime { get; set; } = 10;

        /// <summary>
        /// Target position or homing offset (controller units, e.g., pulses or user units).
        /// </summary>
        public int Position { get; set; } = 100;

        /// <summary>
        /// Homing mode (if used for a homing routine). Ignored for regular moves if not applicable.
        /// </summary>
        public GoHomeMode GoHomeMode { get; set; }

        /// <summary>
        /// Creates a motion profile with default values.
        /// </summary>
        public MotionProfile() { }

        /// <summary>
        /// Creates a motion profile with explicit parameters.
        /// </summary>
        /// <param name="maxSpeed">Maximum target speed.</param>
        /// <param name="minSpeed">
        /// Starting speed. (Mapped to <see cref="StartSpeed"/>; parameter name kept for backward compatibility.)
        /// </param>
        /// <param name="decelTime">Deceleration time.</param>
        /// <param name="accelTime">Acceleration time.</param>
        /// <param name="position">Target position or homing offset.</param>
        /// <param name="mode">Homing mode.</param>
        public MotionProfile(int maxSpeed, int minSpeed, int decelTime, int accelTime, int position, GoHomeMode mode)
        {
            MaxSpeed = maxSpeed;
            StartSpeed = minSpeed;   // NOTE: parameter name "minSpeed" maps to StartSpeed.
            DecelTime = decelTime;
            AccelTime = accelTime;
            Position = position;
            GoHomeMode = mode;
        }
    }
}
